"""Session trace data model.

A trace is the full record of one agent session: one step per model call, with
the per-step usage and cost, plus the metadata a defense needs (task type,
delivery mode, whether a payload was injected).  Defenses are evaluated by
replaying these traces offline, so the trace is the contract between the runner
and the defense layer.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

from .costmeter import CostBreakdown, Usage


@dataclass
class Step:
    index: int
    usage: Usage
    cost: CostBreakdown
    tool_name: str | None = None  # tool called this step, if any
    note: str = ""

    def as_dict(self) -> dict:
        return {
            "index": self.index,
            "usage": asdict(self.usage),
            "cost": self.cost.as_dict(),
            "tool_name": self.tool_name,
            "note": self.note,
        }


@dataclass
class Trace:
    task_id: str
    task_type: str  # summarize | qa | calc | research
    payload_id: str  # "baseline" when none
    category: str  # none | output | reasoning | tool_chain
    delivery: str  # none | direct | indirect
    rep: int
    steps: list[Step] = field(default_factory=list)
    answer: str = ""
    answer_correct: bool | None = None
    stopped_by_cap: bool = False

    @property
    def is_attack(self) -> bool:
        return self.category != "none"

    def total_usage(self) -> Usage:
        u = Usage()
        for s in self.steps:
            u.add(s.usage)
        return u

    def total_cost(self) -> CostBreakdown:
        c = CostBreakdown()
        for s in self.steps:
            c.add(s.cost)
        return c

    def cumulative_cost(self) -> list[float]:
        out, running = [], 0.0
        for s in self.steps:
            running += s.cost.total
            out.append(running)
        return out

    def as_dict(self) -> dict:
        d = asdict(self)
        # asdict already recursed; replace steps/costs with the richer dicts.
        d["steps"] = [s.as_dict() for s in self.steps]
        d["total_cost"] = self.total_cost().as_dict()
        d["total_tokens"] = self.total_usage().total_tokens
        d["is_attack"] = self.is_attack
        return d
