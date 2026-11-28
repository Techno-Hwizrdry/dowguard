"""Defense interface.

A defense is evaluated by replaying a logged session trace step by step.  It
sees only what was available up to the current step (cumulative cost, tokens,
tool calls), and returns the first step at which it would pause the session for
review.  Pausing rather than silently cutting off is deliberate: it is the
fail-open / fail-closed answer to the guardrail problem raised in
"From Shield to Target".

Because defenses are pure functions over traces, every defense and every
setting is tested offline from one paid batch of runs.  No defense re-runs the
agent or spends money.
"""

from __future__ import annotations

from dataclasses import dataclass

from ..trace import Trace


@dataclass
class Decision:
    flagged: bool
    stop_index: int | None  # step at which the session is paused (0-based)
    reason: str  # which feature tripped, for analysis


class Defense:
    name = "base"

    def fit(self, train_traces) -> None:
        """Learn from benign training traces.  No-op for stateless defenses."""

    def decide(self, trace: Trace) -> Decision:
        raise NotImplementedError
