"""Command-line interface for dowguard.

    python -m dowguard.cli run     --backend mock --out results/run/traces.jsonl
    python -m dowguard.cli report  --traces results/run/traces.jsonl --out results/run
    python -m dowguard.cli all     --backend mock --out results/run

`run` executes the agent over the benign and attack sets and logs traces.
`report` scores logged traces into tables and charts.  `all` does both.
Use `--backend anthropic` on a machine with ANTHROPIC_API_KEY set to run the
real experiments; `--backend mock` needs no key and spends nothing.
"""

from __future__ import annotations

import argparse
import os

from .report import generate
from .runner import RunnerConfig, run

_DEFAULT_DATA = os.path.join(os.path.dirname(__file__), "data")


def _cfg(args) -> RunnerConfig:
    cfg = RunnerConfig()
    if args.reps is not None:
        cfg.reps = args.reps
    if args.cap is not None:
        cfg.cap = args.cap
    if args.price_sheet:
        cfg.price_sheet = args.price_sheet
    if args.attacks_per_type is not None:
        cfg.attacks_per_type = args.attacks_per_type
    if args.budget is not None:
        cfg.budget = args.budget
    if args.skip_benign:
        cfg.skip_benign = True
    if args.payloads:
        cfg.attack_payloads = [x.strip() for x in args.payloads.split(",") if x.strip()]
    if args.attack_tasks:
        cfg.attack_tasks = [
            x.strip() for x in args.attack_tasks.split(",") if x.strip()
        ]
    return cfg


def main(argv=None):
    ap = argparse.ArgumentParser(prog="dowguard")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument(
            "--data", default=_DEFAULT_DATA, help="data dir (tasks, payloads, corpus)"
        )
        p.add_argument(
            "--backend", default="mock", choices=["mock", "anthropic", "ollama"]
        )
        p.add_argument("--reps", type=int, default=None)
        p.add_argument(
            "--cap", type=float, default=None, help="hard per-session spending cap ($)"
        )
        p.add_argument("--price-sheet", default=None, choices=["cheap", "reasoning"])
        p.add_argument(
            "--attacks-per-type",
            type=int,
            default=None,
            help="tasks per type that receive attacks (default 2)",
        )
        p.add_argument(
            "--budget",
            type=float,
            default=None,
            help="stop the whole run once metered spend reaches this ($)",
        )
        p.add_argument(
            "--skip-benign", action="store_true", help="run attack sessions only"
        )
        p.add_argument(
            "--payloads",
            default=None,
            help="comma-separated attack payload ids (default: all seven)",
        )
        p.add_argument(
            "--attack-tasks",
            default=None,
            help="comma-separated task ids to attack (overrides --attacks-per-type)",
        )

    pr = sub.add_parser("run", help="run the agent and log traces")
    common(pr)
    pr.add_argument("--out", required=True, help="output traces.jsonl path")

    prep = sub.add_parser("report", help="score logged traces")
    prep.add_argument("--traces", required=True)
    prep.add_argument(
        "--out", required=True, help="output directory for tables and charts"
    )

    prp = sub.add_parser(
        "reprice", help="re-meter logged traces with a price sheet (offline)"
    )
    prp.add_argument("--traces", required=True, help="input traces.jsonl")
    prp.add_argument(
        "--out", required=True, help="output traces.jsonl (may equal --traces)"
    )
    prp.add_argument(
        "--price-sheet",
        default=None,
        choices=["cheap", "reasoning"],
        help="default: the sheet named in the traces' manifest",
    )

    pall = sub.add_parser("all", help="run then report into a directory")
    common(pall)
    pall.add_argument("--out", required=True, help="output directory")

    args = ap.parse_args(argv)

    if args.cmd == "run":
        m = run(args.data, args.out, _cfg(args), backend_name=args.backend)
        print(
            f"ran {m['n_benign_sessions']} benign + {m['n_attack_sessions']} attack sessions"
        )
        print(f"traces: {args.out}")
    elif args.cmd == "report":
        out = generate(args.traces, args.out)
        print("wrote:", out["markdown"])
        for c in out["charts"]:
            print("  chart:", c)
    elif args.cmd == "reprice":
        import json

        from .scoring import reprice_file

        man_in = os.path.splitext(args.traces)[0] + ".manifest.json"
        manifest = None
        if os.path.exists(man_in):
            with open(man_in) as fh:
                manifest = json.load(fh)
        sheet = args.price_sheet or (manifest or {}).get("price_sheet")
        if sheet not in ("cheap", "reasoning"):
            ap.error("--price-sheet is required when the traces have no manifest")
        r = reprice_file(args.traces, args.out, sheet)
        if manifest is not None:
            manifest["metered_spend_old_prices"] = manifest.get("metered_spend")
            manifest["metered_spend"] = r["total"]
            manifest["repriced"] = (
                f"re-metered offline with the '{sheet}' sheet "
                "(Anthropic list prices, platform.claude.com pricing page, "
                "retrieved 2026-11-28); no tool fee"
            )
            with open(os.path.splitext(args.out)[0] + ".manifest.json", "w") as fh:
                json.dump(manifest, fh, indent=2)
        print(
            f"repriced {r['sessions']} sessions with '{sheet}': ${r['total']:.4f} "
            f"({r['legacy_cache_write_steps']} legacy cache-write steps split, "
            f"prefix {r['prefix']} tok)"
        )
    elif args.cmd == "all":
        traces = os.path.join(args.out, "traces.jsonl")
        m = run(args.data, traces, _cfg(args), backend_name=args.backend)
        print(
            f"ran {m['n_benign_sessions']} benign + {m['n_attack_sessions']} attack sessions"
        )
        out = generate(traces, args.out)
        print("wrote:", out["markdown"])
        for c in out["charts"]:
            print("  chart:", c)


if __name__ == "__main__":
    main()
