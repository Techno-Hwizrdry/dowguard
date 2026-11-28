"""Fixed per-session budget cap: the baseline defense.

Stop the session the first time its cumulative dollar cost reaches a single
global budget.  This is the naive control the template defense has to beat.  A
cap set low enough to catch cheap-but-inflated attacks also cuts off legitimate
expensive task types; a cap set high enough to let those finish lets slow or
cheap attacks through.  The experiment measures exactly that trade.
"""

from __future__ import annotations

from ..trace import Trace
from .base import Decision, Defense


class FixedCapDefense(Defense):
    def __init__(self, budget: float):
        self.budget = budget
        # 4 decimals: cheap-tier budgets are fractions of a cent and collide at 2.
        self.name = f"fixed_cap(${budget:.4f})"

    def decide(self, trace: Trace) -> Decision:
        running = 0.0
        for s in trace.steps:
            running += s.cost.total
            if running >= self.budget:
                return Decision(True, s.index, f"cost>={self.budget:.4f}")
        return Decision(False, None, "")
