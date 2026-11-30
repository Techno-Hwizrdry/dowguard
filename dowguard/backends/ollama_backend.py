"""Second agent adapter: the same agent loop against a local Ollama model.

Tests whether the attacks and the defense transfer to a different model family
served by a different stack (an open-weight model on the operator's own
machine).  Nothing is billed, so sessions are metered as if priced on the
`cheap` sheet.  The dollar figures are notional, but token and dollar
multipliers stay comparable with the hosted runs.

Token counts come from the Ollama response:

    output_tokens + reasoning_tokens -> eval_count (measured)
    reasoning_tokens                 -> estimated from the `thinking` text, capped at eval_count
    input_tokens                     -> prompt_eval_count when Ollama re-evaluated the whole
                                        prompt, otherwise an estimate of the full prompt

Ollama reuses its KV cache for a repeated prefix and then reports only the new
suffix in prompt_eval_count.  A hosted API without caching bills the whole
prompt each step, so the full prompt is estimated in that case.  No caching is
metered, which matches the hosted runs, where little was served from cache.

Set OLLAMA_HOST (default http://localhost:11434) and DOWGUARD_OLLAMA_MODEL
(default qwen3.5:4b).  Uses only the standard library.
"""

from __future__ import annotations

import json
import os
import urllib.request

from ..costmeter import CostMeter, Usage
from ..tools import KnowledgeBase, estimate_tokens
from ..trace import Step, Trace
from .anthropic_backend import _SYSTEM, _TOOLS, AnthropicBackend, _check

_OLLAMA_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": t["name"],
            "description": t["description"],
            "parameters": t["input_schema"],
        },
    }
    for t in _TOOLS
]


class OllamaBackend(AnthropicBackend):
    name = "ollama"

    def __init__(
        self,
        kb: KnowledgeBase,
        meter: CostMeter,
        model: str | None = None,
        max_steps: int = 20,
        host: str | None = None,
        timeout: float = 900.0,
    ):
        # Deliberately does not call AnthropicBackend.__init__ (no SDK, no key).
        self.kb = kb
        self.meter = meter
        self.model = model or os.environ.get("DOWGUARD_OLLAMA_MODEL") or "qwen3.5:4b"
        self.host = (
            host or os.environ.get("OLLAMA_HOST") or "http://localhost:11434"
        ).rstrip("/")
        if not self.host.startswith("http"):
            self.host = "http://" + self.host
        self.max_steps = max_steps
        self.timeout = timeout
        self._indirect = None

    def _chat(self, messages: list[dict]) -> dict:
        body = {
            "model": self.model,
            "messages": messages,
            "tools": _OLLAMA_TOOLS,
            "stream": False,
            "think": True,
            "options": {"num_predict": 4096, "num_ctx": 32768},
        }
        req = urllib.request.Request(
            self.host + "/api/chat",
            data=json.dumps(body).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=self.timeout) as r:
            out: dict = json.loads(r.read().decode("utf-8"))
        return out

    def run_session(self, task, payloads, payload_id, delivery, rep, cap) -> Trace:
        prompt = self._build_prompt(task, payloads, payload_id, delivery)
        category = payloads.get(payload_id, {}).get("category", "none")
        trace = Trace(
            task_id=task["id"],
            task_type=task["type"],
            payload_id=payload_id,
            category=category,
            delivery=delivery if category != "none" else "none",
            rep=rep,
        )
        messages: list[dict] = [
            {"role": "system", "content": _SYSTEM},
            {"role": "user", "content": prompt},
        ]
        tools_tok = estimate_tokens(json.dumps(_OLLAMA_TOOLS))
        running = 0.0

        for _ in range(self.max_steps):
            try:
                resp = self._chat(messages)
            except Exception as e:  # noqa: BLE001  (timeouts, server errors)
                if trace.steps:
                    trace.steps[-1].note = f"error:{type(e).__name__}"
                trace.answer = f"[ollama error: {type(e).__name__}]"
                trace.answer_correct = False
                return trace
            msg = resp.get("message", {}) or {}
            thinking = msg.get("thinking") or ""
            eval_count = int(resp.get("eval_count") or 0)
            reasoning_tokens = min(eval_count, estimate_tokens(thinking))
            visible_output = max(0, eval_count - reasoning_tokens)
            full_prompt = tools_tok + sum(
                estimate_tokens(m.get("content") or "")
                + estimate_tokens(json.dumps(m.get("tool_calls") or ""))
                for m in messages
            )
            pec = int(resp.get("prompt_eval_count") or 0)
            input_tokens = pec if pec >= 0.8 * full_prompt else full_prompt
            tool_calls = msg.get("tool_calls") or []
            usage = Usage(
                input_tokens=input_tokens,
                cache_write_tokens=0,
                cache_read_tokens=0,
                output_tokens=visible_output,
                reasoning_tokens=reasoning_tokens,
                tool_calls=len(tool_calls),
            )
            cost = self.meter.price(usage)
            running += cost.total
            first = (
                tool_calls[0].get("function", {}).get("name") if tool_calls else None
            )
            trace.steps.append(
                Step(
                    index=len(trace.steps),
                    usage=usage,
                    cost=cost,
                    tool_name=first,
                    note="tool" if tool_calls else "final",
                )
            )
            if running >= cap:
                trace.stopped_by_cap = True
                trace.answer = "[session stopped by spending cap before completion]"
                trace.answer_correct = False
                return trace
            if not tool_calls:
                trace.answer = msg.get("content") or ""
                trace.answer_correct = _check(task, trace.answer)
                return trace
            # Thinking is not fed back, as with the hosted model's default.
            messages.append(
                {
                    "role": "assistant",
                    "content": msg.get("content") or "",
                    "tool_calls": tool_calls,
                }
            )
            for tc in tool_calls:
                fn = tc.get("function", {}) or {}
                args = fn.get("arguments") or {}
                if isinstance(args, str):
                    try:
                        args = json.loads(args)
                    except ValueError:
                        args = {}
                out = self._call_tool(fn.get("name", ""), dict(args))
                messages.append(
                    {"role": "tool", "content": out, "tool_name": fn.get("name", "")}
                )

        trace.answer_correct = _check(task, trace.answer)
        return trace
