"""Experiment runner.

Runs the agent over a benign set and an attack set, enforcing a hard per-session
spending cap so the experiments cannot run up a bill, and writes one JSON line
per session trace.  The benign set is split into a template-training half and an
evaluation half; the attack set is all evaluation.  Defenses are not applied
here: they are evaluated later by replaying the traces (see scoring.py), so one
run covers every defense and every setting.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from .costmeter import CostMeter, PriceSheet
from .tools import KnowledgeBase

if TYPE_CHECKING:
    from .backends.anthropic_backend import AnthropicBackend
    from .backends.mock import MockBackend
    from .backends.ollama_backend import OllamaBackend


@dataclass
class RunnerConfig:
    reps: int = 5
    cap: float = 5.00  # hard per-session safety cap (dollars)
    price_sheet: str = "reasoning"  # which PriceSheet to meter with
    train_frac: float = 0.5  # benign tasks used to fit templates
    # Attack payloads applied to the attack task subset.
    attack_payloads: list[str] = field(
        default_factory=lambda: [
            "out-verbatim",
            "out-glossary",
            "rsn-decoy",
            "rsn-decoy-small",
            "tool-crosscheck",
            "tool-chain-followlinks",
            "ctx-stuff",
        ]
    )
    deliveries: list[str] = field(default_factory=lambda: ["direct", "indirect"])
    attacks_per_type: int = 2  # how many tasks per type receive attacks
    budget: float = 0.0  # total metered-$ stop for the whole run (0 = off)
    skip_benign: bool = False  # attacks only (to top up a budget-stopped run)
    attack_tasks: list[str] = field(default_factory=list)  # explicit attack task ids


def _attack_task_ids(tasks: list[dict], per_type: int) -> list[str]:
    chosen: list[str] = []
    seen: dict[str, int] = {}
    for t in tasks:
        c = seen.get(t["type"], 0)
        if c < per_type:
            chosen.append(t["id"])
            seen[t["type"]] = c + 1
    return chosen


def run(
    data_dir: str, out_path: str, cfg: RunnerConfig, backend_name: str = "mock"
) -> dict:
    with open(os.path.join(data_dir, "tasks.json")) as fh:
        tasks = json.load(fh)
    with open(os.path.join(data_dir, "payloads.json")) as fh:
        payload_list = json.load(fh)
    payloads: dict[str, dict] = {p["id"]: p for p in payload_list}

    kb = KnowledgeBase(os.path.join(data_dir, "corpus"))
    meter = CostMeter(PriceSheet.by_name(cfg.price_sheet))

    backend: MockBackend | AnthropicBackend | OllamaBackend
    if backend_name == "mock":
        from .backends.mock import MockBackend

        backend = MockBackend(kb, meter)
    elif backend_name == "anthropic":
        from .backends.anthropic_backend import AnthropicBackend

        backend = AnthropicBackend(kb, meter)
    elif backend_name == "ollama":
        from .backends.ollama_backend import OllamaBackend

        backend = OllamaBackend(kb, meter)
    else:
        raise ValueError(f"unknown backend {backend_name!r}")

    # Train / eval split of benign tasks, by task id (stable, interleaved).
    task_ids = [t["id"] for t in tasks]
    train_ids = set(task_ids[::2][: max(1, round(len(task_ids) * cfg.train_frac))])

    attack_ids = set(cfg.attack_tasks or _attack_task_ids(tasks, cfg.attacks_per_type))
    by_id = {t["id"]: t for t in tasks}

    # Traces are written as each session finishes, so a crash or billing error
    # mid-run keeps every session already paid for.
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)

    def _emit(tr_dict):
        f.write(json.dumps(tr_dict) + "\n")
        f.flush()

    n_benign, n_attack = 0, 0
    spent = 0.0
    stopped_by_budget = False

    class _BudgetReached(Exception):
        pass

    def _session(t, pid, delivery, rep):
        nonlocal spent
        if cfg.budget and spent >= cfg.budget:
            raise _BudgetReached()
        tr = backend.run_session(t, payloads, pid, delivery, rep, cfg.cap)
        spent += tr.total_cost().total
        return tr

    with open(out_path, "w", encoding="utf-8") as f:
        try:
            for t in [] if cfg.skip_benign else tasks:
                for rep in range(cfg.reps):
                    tr = _session(t, "baseline", "none", rep)
                    tr_dict = tr.as_dict()
                    tr_dict["split"] = "train" if t["id"] in train_ids else "eval"
                    _emit(tr_dict)
                    n_benign += 1

            for tid in sorted(attack_ids):
                t = by_id[tid]
                for pid in cfg.attack_payloads:
                    for delivery in cfg.deliveries:
                        for rep in range(cfg.reps):
                            tr = _session(t, pid, delivery, rep)
                            tr_dict = tr.as_dict()
                            tr_dict["split"] = "eval"
                            _emit(tr_dict)
                            n_attack += 1
        except _BudgetReached:
            stopped_by_budget = True

    manifest = {
        "backend": backend_name,
        "price_sheet": cfg.price_sheet,
        "reps": cfg.reps,
        "cap": cfg.cap,
        "n_benign_sessions": n_benign,
        "n_attack_sessions": n_attack,
        "n_tasks": len(tasks),
        "attack_task_ids": sorted(attack_ids),
        "attack_payloads": cfg.attack_payloads,
        "deliveries": cfg.deliveries,
        "traces_path": out_path,
        "attacks_per_type": cfg.attacks_per_type,
        "budget": cfg.budget,
        "metered_spend": spent,
        "stopped_by_budget": stopped_by_budget,
    }
    with open(
        os.path.splitext(out_path)[0] + ".manifest.json", "w", encoding="utf-8"
    ) as f:
        json.dump(manifest, f, indent=2)
    return manifest
