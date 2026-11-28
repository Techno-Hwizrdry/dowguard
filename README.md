# dowguard

A denial-of-wallet (DoW) measurement and defense framework for metered LLM
agents.  Built for CS787 (AI and Cybersecurity).

The research question is defense-first: **can a lightweight per-session,
usage-template defense stop denial-of-wallet payloads before they reach a cost
threshold, without degrading legitimate task completion, and does it beat a
fixed budget cap?**  Cost measurement is the evaluation metric plus a short
attack characterization that tells the defense what to watch.

## What it does

1. Runs a small tool-using agent (search_docs, read_file, calculator) over a set
   of benign tasks and a set of cost-inflation attacks.
2. Meters every session with a **per-channel cost meter** (input, cached input,
   output, reasoning, tool fees), because a token multiplier is not a dollar
   multiplier in an agent loop.
3. Logs each session as a **trace**, then evaluates every defense by **replaying
   the traces offline**, so one paid batch of runs covers every defense and
   every setting.

## Layout

```
dowguard/
  costmeter.py          per-channel pricing (PriceSheet, Usage, CostMeter)
  tools.py              knowledge base + the three tools
  trace.py              session trace data model
  backends/
    mock.py             deterministic simulator (no API key, no spend)
    anthropic_backend.py  real agent loop against the Anthropic API
  defenses/
    fixedcap.py         baseline: fixed per-session budget cap
    template.py         usage-template defense (learned per task type)
  runner.py             runs the experiment matrix, enforces a spending cap
  scoring.py            characterization + defense replay metrics
  report.py             Markdown tables + charts
  cli.py                command-line entry point
  data/
    tasks.json          40 benign tasks (summarize, qa, calc, research)
    payloads.json       attack payloads by category (output, reasoning, tool_chain)
    corpus/             the local knowledge base documents
tests/                  pytest suite (mock only, no API calls)
```

## Running it

No API key, nothing spent (validates the whole pipeline and produces
illustrative results):

```
pip install -e .
python -m dowguard.cli all --backend mock --out results/mock
```

Real experiments on a machine with a key (`ANTHROPIC_API_KEY` set):

```
pip install -e ".[real]"
python -m dowguard.cli all --backend anthropic --price-sheet cheap --out results/real-cheap --cap 0.50
```

The hard `--cap` is a per-session spending cap enforced by the runner so a
runaway session cannot run up the bill.  It is separate from the defenses, which
are evaluated afterward by replaying the logged traces.

Outputs land in the `--out` directory: `traces.jsonl`, `results.md`,
`results.json`, and four charts.

## Notes

* All attacks target an agent the project builds and runs itself, so no load or
  cost is ever sent to anyone else's service.
* The mock backend's token counts are modelled, not measured; use it for
  pipeline validation and illustrative figures, and the Anthropic backend for
  the numbers that go in the paper.
