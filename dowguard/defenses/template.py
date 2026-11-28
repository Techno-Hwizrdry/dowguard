"""Usage-template defense.

Learns a per-task-type profile of what a normal session looks like, then flags a
session that departs from its template.  This is the professor's suggestion:
scope the defense per session and build it around usage templates that cover
legitimate use.

For each task type the defense learns an envelope from benign training sessions:
the largest benign value of each monitored feature, widened by a margin.  At
evaluation it replays a session and, at each step, compares the cumulative value
of each feature against that type's envelope.  The first feature to exceed its
envelope pauses the session.  Monitored features are the ones a denial-of-wallet
payload moves: output tokens, reasoning tokens, tool calls, context size, step
count, and spend velocity (dollars per step).

Unlike a fixed cap, the envelope is cost-aware *and* shape-aware, and it is
specific to the task type, so an expensive-but-normal research session and a
cheap-but-inflated attack are judged against different baselines.
"""

from __future__ import annotations

from ..trace import Trace
from .base import Decision, Defense

_FEATURES = ("output", "reasoning", "tool_calls", "context", "steps", "velocity")


def _cumulative(trace: Trace) -> list[dict[str, float]]:
    """Cumulative feature values after each step."""
    out, o, r, tc, ctx, cost = [], 0, 0, 0, 0, 0.0
    for s in trace.steps:
        o += s.usage.output_tokens
        r += s.usage.reasoning_tokens
        tc += s.usage.tool_calls
        ctx += s.usage.input_tokens  # fresh input added this step
        cost += s.cost.total
        steps = s.index + 1
        out.append(
            {
                "output": o,
                "reasoning": r,
                "tool_calls": tc,
                "context": ctx,
                "steps": steps,
                "velocity": cost / steps,
            }
        )
    return out


class TemplateDefense(Defense):
    def __init__(self, margin: float = 0.25):
        self.margin = margin
        self.name = f"template(m={margin:.2f})"
        self.envelope: dict[str, dict[str, float]] = {}
        self.global_env: dict[str, float] = {}

    def fit(self, train_traces: list[Trace]) -> None:
        by_type: dict[str, list[Trace]] = {}
        for t in train_traces:
            if t.is_attack or t.stopped_by_cap:
                continue  # templates are learned from clean, complete sessions
            by_type.setdefault(t.task_type, []).append(t)

        def envelope_for(traces: list[Trace]) -> dict[str, float]:
            env = {f: 0.0 for f in _FEATURES}
            for t in traces:
                final = _cumulative(t)[-1]
                for f in _FEATURES:
                    env[f] = max(env[f], final[f])
            # Widen by the margin so normal variation is not flagged.
            return {f: v * (1.0 + self.margin) for f, v in env.items()}

        all_clean = [t for v in by_type.values() for t in v]
        self.global_env = (
            envelope_for(all_clean)
            if all_clean
            else {f: float("inf") for f in _FEATURES}
        )
        for ttype, traces in by_type.items():
            self.envelope[ttype] = envelope_for(traces)

    def decide(self, trace: Trace) -> Decision:
        env = self.envelope.get(trace.task_type, self.global_env)
        for cum in _cumulative(trace):
            for f in _FEATURES:
                if cum[f] > env.get(f, float("inf")):
                    idx = cum["steps"] - 1
                    return Decision(True, int(idx), f"{f}>envelope")
        return Decision(False, None, "")
