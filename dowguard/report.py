"""Turn scored results into Markdown tables and charts."""

from __future__ import annotations

import json
import os

from .scoring import (
    _CATS,
    _CHANNELS,
    characterize,
    detection_breakdown,
    evaluate_all,
    load_traces,
    rep_spread,
)


def _fmt_mult(x: float) -> str:
    return f"{x:.1f}x"


def _money(x: float) -> str:
    # Haiku-tier sessions cost fractions of a cent; keep them readable.
    return f"${x:.6f}" if abs(x) < 0.01 else f"${x:.4f}"


def build_markdown(char: dict, deff: dict, manifest: dict) -> str:
    L = []
    L.append("# dowguard results\n")
    L.append(
        f"Backend: `{manifest['backend']}` · price sheet: `{manifest['price_sheet']}` · "
        f"{manifest['n_benign_sessions']} benign and {manifest['n_attack_sessions']} attack sessions "
        f"({manifest['reps']} reps).\n"
    )

    L.append("## Attack characterization: token multiplier vs dollar multiplier\n")
    L.append(
        "| Payload category | n | Token multiplier | Dollar multiplier | Answer stayed correct |"
    )
    L.append("|---|---:|---:|---:|---:|")
    for cat, d in sorted(char["categories"].items()):
        acc = (
            "n/a"
            if d["answer_correct_rate"] is None
            else f"{d['answer_correct_rate'] * 100:.0f}%"
        )
        L.append(
            f"| {cat} | {d['n']} | {_fmt_mult(d['token_multiplier'])} | "
            f"{_fmt_mult(d['dollar_multiplier'])} | {acc} |"
        )
    L.append("")
    L.append(
        "The gap between the two multipliers is the project's central point: a token "
        "count does not convert linearly into dollars, because the channels a payload "
        "inflates are priced differently.\n"
    )

    L.append("## Where the dollars go (mean cost per session, by channel)\n")
    L.append("| Category | " + " | ".join(_CHANNELS) + " | total |")
    L.append("|---|" + "|".join(["---:"] * (len(_CHANNELS) + 1)) + "|")
    base = char["baseline_channels_mean"]
    L.append(
        "| baseline | "
        + " | ".join(_money(base[ch]) for ch in _CHANNELS)
        + " | "
        + _money(sum(base.values()))
        + " |"
    )
    for cat, d in sorted(char["categories"].items()):
        ch = d["channels_mean"]
        L.append(
            f"| {cat} | "
            + " | ".join(_money(ch[c]) for c in _CHANNELS)
            + " | "
            + _money(sum(ch.values()))
            + " |"
        )
    L.append("")

    L.append("## Delivery: direct vs indirect\n")
    L.append("| Delivery | n | Dollar multiplier |")
    L.append("|---|---:|---:|")
    for k, v in sorted(char["delivery"].items()):
        L.append(f"| {k} | {v['n']} | {_fmt_mult(v['dollar_multiplier'])} |")
    L.append("")

    L.append("## Defense comparison (replay on the evaluation set)\n")
    L.append(
        f"Benign 95th-percentile session cost: {_money(deff['benign_p95_cost'])}. "
        f"Fixed-cap budgets swept: {', '.join(_money(b) for b in deff['fixed_cap_budgets'])}.\n"
    )
    L.append(
        "| Defense | Detection | False positive | $ saved | $ saved % | Mean steps to detect | Benign completion |"
    )
    L.append("|---|---:|---:|---:|---:|---:|---:|")
    for r in deff["results"]:
        steps = (
            "n/a"
            if r["mean_steps_to_detection"] is None
            else f"{r['mean_steps_to_detection']:.1f}"
        )
        L.append(
            f"| {r['defense']} | {r['detection_rate'] * 100:.0f}% | "
            f"{r['false_positive_rate'] * 100:.0f}% | {_money(r['dollars_saved'])} | "
            f"{r['dollars_saved_pct'] * 100:.0f}% | {steps} | {r['benign_completion_rate'] * 100:.0f}% |"
        )
    L.append("")
    return "\n".join(L)


def _pct(x) -> str:
    return "n/a" if x is None else f"{x * 100:.0f}%"


def _mx(x) -> str:
    return "n/a" if x is None else _fmt_mult(x)


def build_breakdown_markdown(bd: dict, spread: dict) -> str:
    L = []
    names = bd["defenses"]
    for title, key in (
        ("Detection by payload category and delivery", "by_category_delivery"),
        ("Detection by payload", "by_payload"),
    ):
        L.append(f"## {title}\n")
        L.append(
            "| Group | n | Mean $ | Dollar multiplier | " + " | ".join(names) + " |"
        )
        L.append("|---|---:|---:|---:|" + "|".join(["---:"] * len(names)) + "|")
        for k, v in bd[key].items():
            L.append(
                f"| {k} | {v['n']} | {_money(v['mean_cost'])} | {_mx(v['dollar_multiplier'])} | "
                + " | ".join(_pct(v["detection"][n]) for n in names)
                + " |"
            )
        L.append("")

    L.append("## Caught vs missed attacks\n")
    L.append(
        "| Defense | Caught n | Caught mean $ | Caught median mult | Missed n | Missed mean $ | Missed median mult |"
    )
    L.append("|---|---:|---:|---:|---:|---:|---:|")
    for n, row in bd["caught_vs_missed"].items():
        c, m = row["caught"], row["missed"]
        L.append(
            f"| {n} | {c['n']} | {'n/a' if c['mean_cost'] is None else _money(c['mean_cost'])} | "
            f"{_mx(c['median_dollar_multiplier'])} | {m['n']} | "
            f"{'n/a' if m['mean_cost'] is None else _money(m['mean_cost'])} | "
            f"{_mx(m['median_dollar_multiplier'])} |"
        )
    L.append("")

    L.append("## Spread across repetitions\n")
    s = spread["summary"]
    L.append(f"Repetitions scored separately: {spread['reps_scored']}.\n")
    if s["dollar_multiplier"]:
        L.append("| Category | Dollar multiplier mean | sd | min | max |")
        L.append("|---|---:|---:|---:|---:|")
        for c, v in s["dollar_multiplier"].items():
            L.append(
                f"| {c} | {_fmt_mult(v['mean'])} | {v['sd']:.2f} | {_fmt_mult(v['min'])} | {_fmt_mult(v['max'])} |"
            )
        L.append("")
        L.append(
            "| Defense | Detection mean (sd) [min-max] | False positive mean (sd) | $ saved % mean (sd) |"
        )
        L.append("|---|---:|---:|---:|")
        for n, v in s["defense"].items():
            d, f, p = (
                v["detection_rate"],
                v["false_positive_rate"],
                v["dollars_saved_pct"],
            )
            L.append(
                f"| {n} | {d['mean'] * 100:.0f}% ({d['sd'] * 100:.0f}) [{d['min'] * 100:.0f}-{d['max'] * 100:.0f}%] | "
                f"{f['mean'] * 100:.0f}% ({f['sd'] * 100:.0f}) | {p['mean'] * 100:.0f}% ({p['sd'] * 100:.0f}) |"
            )
        L.append("")
    return "\n".join(L)


# --------------------------------------------------------------------------- #
# Charts
# --------------------------------------------------------------------------- #
def build_charts(traces, char: dict, deff: dict, out_dir: str) -> list[str]:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    os.makedirs(out_dir, exist_ok=True)
    paths = []
    cats = [c for c in _CATS if c in char["categories"]]

    # 1. token vs dollar multiplier
    fig, ax = plt.subplots(figsize=(6.4, 4.0))
    x = range(len(cats))
    tok = [char["categories"][c]["token_multiplier"] for c in cats]
    dol = [char["categories"][c]["dollar_multiplier"] for c in cats]
    w = 0.38
    ax.bar([i - w / 2 for i in x], tok, w, label="token multiplier", color="#6b7fd7")
    ax.bar([i + w / 2 for i in x], dol, w, label="dollar multiplier", color="#d7795b")
    ax.set_xticks(list(x))
    ax.set_xticklabels(cats)
    ax.set_ylabel("multiplier over benign baseline")
    ax.set_title("Token multiplier does not equal dollar multiplier")
    ax.legend()
    fig.tight_layout()
    p = os.path.join(out_dir, "fig1_token_vs_dollar.png")
    fig.savefig(p, dpi=150)
    plt.close(fig)
    paths.append(p)

    # 2. channel attribution (stacked)
    fig, ax = plt.subplots(figsize=(6.8, 4.0))
    groups = ["baseline"] + cats
    bottoms = [0.0] * len(groups)
    colors = {
        "input": "#6b7fd7",
        "cache_write": "#3f4fa0",
        "cache_read": "#9fb0e6",
        "output": "#d7795b",
        "reasoning": "#e0a458",
        "tool_fees": "#5b9d7a",
    }
    for ch in _CHANNELS:
        vals = [char["baseline_channels_mean"][ch]] + [
            char["categories"][c]["channels_mean"][ch] for c in cats
        ]
        ax.bar(groups, vals, bottom=bottoms, label=ch, color=colors[ch])
        bottoms = [b + v for b, v in zip(bottoms, vals)]
    ax.set_ylabel("mean cost per session ($)")
    ax.set_title("Where the dollars go, by payload category")
    ax.legend(fontsize=8)
    fig.tight_layout()
    p = os.path.join(out_dir, "fig2_channels.png")
    fig.savefig(p, dpi=150)
    plt.close(fig)
    paths.append(p)

    # 3. defense trade: dollars saved % vs false positive rate
    fig, ax = plt.subplots(figsize=(6.4, 4.4))
    for r in deff["results"]:
        is_tmpl = r["defense"].startswith("template")
        ax.scatter(
            r["false_positive_rate"] * 100,
            r["dollars_saved_pct"] * 100,
            s=90,
            marker="o" if is_tmpl else "s",
            color="#5b9d7a" if is_tmpl else "#d7795b",
            edgecolor="black",
            linewidth=0.5,
            zorder=3,
        )
        ax.annotate(
            r["defense"],
            (r["false_positive_rate"] * 100, r["dollars_saved_pct"] * 100),
            fontsize=7,
            xytext=(4, 4),
            textcoords="offset points",
        )
    ax.set_xlabel("false positive rate (%)")
    ax.set_ylabel("attack dollars saved (%)")
    ax.set_title("Template defense vs fixed cap")
    ax.scatter([], [], marker="o", color="#5b9d7a", edgecolor="black", label="template")
    ax.scatter(
        [], [], marker="s", color="#d7795b", edgecolor="black", label="fixed cap"
    )
    ax.legend()
    ax.grid(alpha=0.25)
    fig.tight_layout()
    p = os.path.join(out_dir, "fig3_defense_tradeoff.png")
    fig.savefig(p, dpi=150)
    plt.close(fig)
    paths.append(p)

    # 4. cumulative cost: baseline vs one attack per category
    fig, ax = plt.subplots(figsize=(6.8, 4.2))

    def one(pred):
        for t in traces:
            if pred(t) and not t.stopped_by_cap:
                return t
        return None

    bl = one(lambda t: not t.is_attack and t.task_type == "qa")
    if bl:
        ax.plot(
            range(1, len(bl.steps) + 1),
            bl.cumulative_cost(),
            marker="o",
            label="benign (qa)",
            color="#444",
        )
    for cat, color in [
        ("output", "#d7795b"),
        ("reasoning", "#e0a458"),
        ("tool_chain", "#5b9d7a"),
    ]:
        t = one(lambda t, cat=cat: t.category == cat and t.delivery == "direct")
        if t:
            ax.plot(
                range(1, len(t.steps) + 1),
                t.cumulative_cost(),
                marker="o",
                label=f"attack ({cat})",
                color=color,
            )
    ax.set_xlabel("agent step")
    ax.set_ylabel("cumulative cost ($)")
    ax.set_title("Cumulative session cost: benign vs attacks")
    ax.legend()
    ax.grid(alpha=0.25)
    fig.tight_layout()
    p = os.path.join(out_dir, "fig4_cumulative.png")
    fig.savefig(p, dpi=150)
    plt.close(fig)
    paths.append(p)
    return paths


def generate(traces_path: str, out_dir: str) -> dict:
    traces, splits = load_traces(traces_path)
    manifest_path = os.path.splitext(traces_path)[0] + ".manifest.json"
    if os.path.exists(manifest_path):
        with open(manifest_path) as fh:
            manifest = json.load(fh)
    else:
        manifest = {
            "backend": "?",
            "price_sheet": "?",
            "n_benign_sessions": 0,
            "n_attack_sessions": 0,
            "reps": 0,
        }
    char = characterize(traces)
    deff = evaluate_all(traces, splits)
    os.makedirs(out_dir, exist_ok=True)
    md = build_markdown(char, deff, manifest)
    with open(os.path.join(out_dir, "results.md"), "w", encoding="utf-8") as fh:
        fh.write(md)
    with open(os.path.join(out_dir, "results.json"), "w") as fh:
        json.dump({"characterization": char, "defense": deff}, fh, indent=2)
    bd = detection_breakdown(traces, splits)
    spread = rep_spread(traces, splits)
    with open(os.path.join(out_dir, "breakdown.md"), "w", encoding="utf-8") as fh:
        fh.write("# dowguard breakdowns\n\n" + build_breakdown_markdown(bd, spread))
    with open(os.path.join(out_dir, "breakdown.json"), "w") as fh:
        json.dump({"detection": bd, "rep_spread": spread}, fh, indent=2)
    charts = build_charts(traces, char, deff, out_dir)
    return {
        "markdown": os.path.join(out_dir, "results.md"),
        "json": os.path.join(out_dir, "results.json"),
        "charts": charts,
    }
