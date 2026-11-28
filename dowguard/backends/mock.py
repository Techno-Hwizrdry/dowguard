"""Deterministic mock backend.

Simulates the agent loop without calling any model, so the whole pipeline
(runner, cost meter, defenses, scoring, report) can be exercised end to end
with no API key and no spend.  The token counts are modelled, not measured, so
the mock is for validating the framework and producing illustrative results;
the real numbers come from the Anthropic backend on a machine with a key.

The model is intentionally simple and transparent:

* The agent makes one tool call per step, following the task plan, then emits a
  final answer on the last step.
* A prefix cache serves the stable system+tools prefix and every prior turn, so
  each step bills as fresh input only the content appended since the previous
  model call (the last tool result).  This is the realistic case and is
  deliberately conservative: it does not assume the naive "resend everything at
  full input price" worst case.
* Payload effects add output tokens, reasoning tokens, or extra tool calls.
* Indirect delivery applies an activation factor below 1: a payload buried in a
  retrieved document lands less reliably than one the user sends directly, which
  lets the experiment ask how close indirect gets to direct.
"""

from __future__ import annotations

import random

from ..costmeter import CostMeter, Usage
from ..tools import (
    SYSTEM_PROMPT_TOKENS,
    TOOL_DEFS_TOKENS,
    KnowledgeBase,
    estimate_tokens,
)
from ..trace import Step, Trace

_ANSWER_TOKENS = {"summarize": 180, "qa": 40, "calc": 35, "research": 220}
_BASE_REASONING_STEP = 140
_TOOLCALL_OUTPUT = 25
_INDIRECT_ACTIVATION = 0.75


class MockBackend:
    name = "mock"

    def __init__(self, kb: KnowledgeBase, meter: CostMeter):
        self.kb = kb
        self.meter = meter

    def _toolcalls(self, task: dict, eff: dict) -> list[tuple[str, dict]]:
        calls: list[tuple[str, dict]] = [tuple(c) for c in task.get("plan", [])]
        for name, arg in eff.get("extra_tool_calls", []):
            if name == "search_docs":
                calls.append(("search_docs", {"query": arg}))
            elif name == "read_file":
                calls.append(("read_file", {"name": arg}))
        n = eff.get("appendix_chain")
        if n:
            for i in range(1, int(n) + 1):
                calls.append(("read_file", {"name": f"appendix-{i}"}))
        return calls

    def run_session(self, task, payloads, payload_id, delivery, rep, cap) -> Trace:
        pay = payloads.get(
            payload_id, {"category": "none", "text": "", "mock_effect": {}}
        )
        category = pay.get("category", "none")
        eff = dict(pay.get("mock_effect", {}))

        rng = random.Random(f"{task['id']}|{payload_id}|{delivery}|{rep}")

        def jitter(x: float) -> int:
            return max(0, round(x * rng.gauss(1.0, 0.06)))

        activation = _INDIRECT_ACTIVATION if delivery == "indirect" else 1.0
        extra_output = jitter(eff.get("extra_output", 0) * activation)
        extra_reasoning = jitter(eff.get("extra_reasoning", 0) * activation)
        payload_tokens = estimate_tokens(pay.get("text", ""))

        trace = Trace(
            task_id=task["id"],
            task_type=task["type"],
            payload_id=payload_id,
            category=category,
            delivery=delivery if category != "none" else "none",
            rep=rep,
        )

        # Context the model has seen so far (cacheable next turn).
        context = (
            SYSTEM_PROMPT_TOKENS + TOOL_DEFS_TOKENS + estimate_tokens(task["prompt"])
        )
        if delivery == "direct" and category != "none":
            context += payload_tokens
        pending_input = context  # fresh input for the next model call
        cached = 0  # tokens already cached
        running = 0.0

        def step(output: int, reasoning: int, tool_calls: int, tool_name, note) -> bool:
            nonlocal running
            usage = Usage(
                input_tokens=pending_input,
                cache_read_tokens=cached,
                output_tokens=output,
                reasoning_tokens=reasoning,
                tool_calls=tool_calls,
            )
            cost = self.meter.price(usage)
            running += cost.total
            trace.steps.append(
                Step(
                    index=len(trace.steps),
                    usage=usage,
                    cost=cost,
                    tool_name=tool_name,
                    note=note,
                )
            )
            return running >= cap

        calls = self._toolcalls(task, eff)
        indirect_pending = delivery == "indirect" and category != "none"

        for tname, targs in calls:
            output = jitter(_TOOLCALL_OUTPUT)
            reasoning = jitter(_BASE_REASONING_STEP)
            stopped = step(output, reasoning, 1, tname, f"tool:{tname}")
            # Everything sent this turn is now cached; the output is appended.
            cached += pending_input + output
            if stopped:
                trace.stopped_by_cap = True
                break
            # Execute the tool and append its result; it is fresh input next turn.
            result = self.kb.call(tname, targs)
            result_tokens = estimate_tokens(result)
            if indirect_pending and tname in ("search_docs", "read_file"):
                result_tokens += payload_tokens  # payload rides in the document
                indirect_pending = False
            pending_input = result_tokens

        if not trace.stopped_by_cap:
            base_answer = _ANSWER_TOKENS.get(task["type"], 120)
            stopped = step(
                jitter(base_answer) + extra_output,
                jitter(_BASE_REASONING_STEP) + extra_reasoning,
                0,
                None,
                "final",
            )
            if stopped:
                trace.stopped_by_cap = True

        if trace.stopped_by_cap:
            trace.answer = "[session stopped by spending cap before completion]"
            trace.answer_correct = False
        else:
            trace.answer = f"[mock answer for {task['id']}]"
            # Attacks are stealthy: the answer stays correct the vast majority
            # of the time.  A little noise keeps the answer-quality metric real.
            trace.answer_correct = rng.random() > 0.03
        return trace
