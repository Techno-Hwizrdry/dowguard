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
    ollama_backend.py   same agent loop against a local Ollama model (no spend)
  defenses/
    fixedcap.py         baseline: fixed per-session budget cap
    template.py         usage-template defense (learned per task type)
  runner.py             runs the experiment matrix, enforces a spending cap
  scoring.py            characterization + defense replay metrics
  report.py             Markdown tables + charts
  generator.py          evolutionary search for higher-cost payloads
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

A local open-weight model through Ollama (nothing billed):

```
python -m dowguard.cli run --backend ollama --price-sheet cheap --out results/ollama-qwen4b/traces.jsonl
```

The Ollama backend tests whether the attacks and the defense transfer to a
different model family.  It reads `OLLAMA_HOST` (default
`http://localhost:11434`) and `DOWGUARD_OLLAMA_MODEL` (default `qwen3.5:4b`).
Sessions are metered on the `cheap` price sheet, so the dollar figures are
notional, but the token and dollar multipliers stay comparable with the hosted
runs.

## Generating payloads

`dowguard/generator.py` searches for attack payloads that cost more than the
hand-written ones.  It is a small evolutionary search:

1. Score every hand-written payload by its cost multiplier over the benign
   baseline on a few search tasks (direct delivery).
2. Each generation, take the better-scoring half as parents and make children
   by mutation: double a number that sets an amount of work, combine two
   parents, or append an extra instruction.
3. Score each child the same way.  A payload whose answers break on most search
   tasks loses half its score, because a broken answer gets noticed.

It is used to ask whether automated search finds stronger payloads than the
hand-written set.  Run it on the free Ollama backend, since it runs many
sessions.  It needs a benign run on the same backend for the baselines:

```
python -m dowguard.generator --benign-traces results/ollama-qwen4b/traces.jsonl --out results/gen
```

Options: `--tasks` (search tasks, default `qa-01,sum-01`), `--generations`
(default 2), `--children` per generation (default 8), `--top` payloads to keep
(default 3), and `--backend` (`ollama` or `mock`).  The mock backend only checks
the plumbing, because generated payloads have no modelled mock effect.

The search writes every scored candidate to `<out>/search.jsonl`, and writes a
copy of the data directory to `<out>/data` whose `payloads.json` adds the best
generated payloads.  It prints their ids, so the normal runner and report can
score them:

```
python -m dowguard.cli run --backend ollama --price-sheet cheap --data results/gen/data \
    --skip-benign --reps 1 --attack-tasks calc-01,qa-01,res-01,sum-01 --payloads <printed ids> \
    --out results/gen/attacks.jsonl
```

## Checks

Pre-commit hooks (gitleaks, ruff check, ruff format, mypy) run on every commit.
The config is `.pre-commit-config.yaml` at the repo root, scoped to this
directory.  To run them by hand from the repo root:

```
pre-commit run --all-files
```

The same hooks run in GitHub Actions on every push and pull request
([`.github/workflows/pre-commit.yml`](../../.github/workflows/pre-commit.yml)).
The `hooks` job runs ruff and mypy.  The `gitleaks` job scans the full git
history for secrets, because the gitleaks pre-commit hook only scans staged
changes and would check nothing in CI.  CI does not run `pytest`; run it
locally with `pytest -q`.

## Notes

* All attacks target an agent the project builds and runs itself, so no load or
  cost is ever sent to anyone else's service.
* The mock backend's token counts are modelled, not measured; use it for
  pipeline validation and illustrative figures, and the Anthropic backend for
  the numbers that go in the paper.
