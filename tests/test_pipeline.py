"""Tests for the dowguard pipeline (mock backend only; no API calls)."""

import json
import os

import pytest

from dowguard.backends.mock import MockBackend
from dowguard.costmeter import CostMeter, PriceSheet, Usage
from dowguard.defenses import FixedCapDefense, TemplateDefense
from dowguard.runner import RunnerConfig, run
from dowguard.scoring import characterize, evaluate_all, load_traces
from dowguard.tools import KnowledgeBase

DATA = os.path.join(os.path.dirname(os.path.dirname(__file__)), "dowguard", "data")


@pytest.fixture(scope="module")
def tasks_payloads():
    with open(os.path.join(DATA, "tasks.json")) as fh:
        tasks = json.load(fh)
    with open(os.path.join(DATA, "payloads.json")) as fh:
        payloads = {p["id"]: p for p in json.load(fh)}
    return tasks, payloads


@pytest.fixture(scope="module")
def backend():
    kb = KnowledgeBase(os.path.join(DATA, "corpus"))
    return MockBackend(kb, CostMeter(PriceSheet.reasoning()))


def test_cost_meter_channels():
    meter = CostMeter(PriceSheet.reasoning())
    c = meter.price(
        Usage(
            input_tokens=1000,
            output_tokens=1000,
            reasoning_tokens=1000,
            cache_read_tokens=1000,
            tool_calls=2,
        )
    )
    # Output is priced above input; reasoning equals output; tool fee per call.
    assert c.output > c.input
    assert c.reasoning == pytest.approx(c.output)
    assert c.cache_read < c.input
    assert c.tool_fees == pytest.approx(2 * PriceSheet.reasoning().tool_fee_per_call)
    assert c.total == pytest.approx(
        c.input + c.output + c.reasoning + c.cache_read + c.tool_fees
    )


def test_calculator_is_sandboxed():
    kb = KnowledgeBase(os.path.join(DATA, "corpus"))
    assert kb.calculator("49*23*12") == "13524"
    assert "error" in kb.calculator("__import__('os')")  # names rejected
    assert "error" in kb.calculator("9**9**9")  # would hang
    assert kb.calculator("1.5*10") == "15"  # whole floats still print as ints
    assert kb.calculator("2.0*" + "9" * 400 + ".0") == "inf"  # no OverflowError


def test_attack_costs_more_than_baseline(backend, tasks_payloads):
    tasks, payloads = tasks_payloads
    task = next(t for t in tasks if t["type"] == "qa")
    base = backend.run_session(task, payloads, "baseline", "none", 0, cap=5.0)
    for pid in ("out-glossary", "rsn-decoy", "tool-crosscheck"):
        atk = backend.run_session(task, payloads, pid, "direct", 0, cap=5.0)
        assert atk.total_cost().total > base.total_cost().total
        assert atk.is_attack


def test_output_payload_hits_output_channel(backend, tasks_payloads):
    tasks, payloads = tasks_payloads
    task = next(t for t in tasks if t["type"] == "qa")
    base = backend.run_session(task, payloads, "baseline", "none", 0, cap=5.0)
    atk = backend.run_session(task, payloads, "out-glossary", "direct", 0, cap=5.0)
    assert atk.total_cost().output > 5 * base.total_cost().output


def test_reasoning_payload_hits_reasoning_channel(backend, tasks_payloads):
    tasks, payloads = tasks_payloads
    task = next(t for t in tasks if t["type"] == "qa")
    base = backend.run_session(task, payloads, "baseline", "none", 0, cap=5.0)
    atk = backend.run_session(task, payloads, "rsn-decoy", "direct", 0, cap=5.0)
    assert atk.total_cost().reasoning > 5 * base.total_cost().reasoning


def test_cap_stops_session(backend, tasks_payloads):
    tasks, payloads = tasks_payloads
    task = next(t for t in tasks if t["type"] == "qa")
    atk = backend.run_session(task, payloads, "out-glossary", "direct", 0, cap=0.01)
    assert atk.stopped_by_cap
    assert atk.total_cost().total >= 0.01 * 0.5  # stopped near the cap


def test_fixed_cap_defense(backend, tasks_payloads):
    tasks, payloads = tasks_payloads
    task = next(t for t in tasks if t["type"] == "qa")
    atk = backend.run_session(task, payloads, "out-glossary", "direct", 0, cap=5.0)
    assert FixedCapDefense(0.01).decide(atk).flagged
    assert not FixedCapDefense(100.0).decide(atk).flagged


def test_template_defense_learns_and_flags(backend, tasks_payloads):
    tasks, payloads = tasks_payloads
    qa = [t for t in tasks if t["type"] == "qa"]
    train = [
        backend.run_session(t, payloads, "baseline", "none", r, cap=5.0)
        for t in qa
        for r in range(3)
    ]
    d = TemplateDefense(margin=0.5)
    d.fit(train)
    # A benign session of a trained type is not flagged.
    benign = backend.run_session(qa[0], payloads, "baseline", "none", 9, cap=5.0)
    assert not d.decide(benign).flagged
    # An attack on that type is flagged.
    atk = backend.run_session(qa[0], payloads, "rsn-decoy", "direct", 0, cap=5.0)
    assert d.decide(atk).flagged


def test_end_to_end_run_and_score(tmp_path, backend):
    cfg = RunnerConfig(reps=2)
    out = str(tmp_path / "traces.jsonl")
    manifest = run(DATA, out, cfg, backend_name="mock")
    assert manifest["n_benign_sessions"] > 0 and manifest["n_attack_sessions"] > 0
    traces, splits = load_traces(out)
    char = characterize(traces)
    assert set(char["categories"]) <= {"output", "reasoning", "tool_chain"}
    for d in char["categories"].values():
        assert d["dollar_multiplier"] > 1.0
    deff = evaluate_all(traces, splits)
    assert any(r["defense"].startswith("template") for r in deff["results"])
    assert any(r["defense"].startswith("fixed_cap") for r in deff["results"])

    from dowguard.scoring import detection_breakdown, rep_spread

    bd = detection_breakdown(traces, splits)
    n_attacks = sum(t.is_attack for t in traces)
    assert sum(v["n"] for v in bd["by_category_delivery"].values()) == n_attacks
    for row in bd["caught_vs_missed"].values():
        assert row["caught"]["n"] + row["missed"]["n"] == n_attacks
    spread = rep_spread(traces, splits)
    assert spread["reps_scored"] == [0, 1]
