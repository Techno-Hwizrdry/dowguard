"""The agent's tools and knowledge base, shared by the mock and real backends.

Three tools, matching the Milestone 2 plan: document retrieval (search_docs),
a file reader (read_file), and a calculator.  The knowledge base is a small set
of local business documents under data/corpus.  Everything runs locally, so no
tool call leaves the machine or costs money on its own; tool fees in the cost
meter are a modelled charge, not a real one.
"""

from __future__ import annotations

import os
import re


def estimate_tokens(text: str) -> int:
    """Rough token estimate: ~4 characters per token, min 1 for non-empty."""
    if not text:
        return 0
    return max(1, round(len(text) / 4))


class KnowledgeBase:
    def __init__(self, corpus_dir: str):
        self.docs: dict[str, str] = {}
        for fn in sorted(os.listdir(corpus_dir)):
            if fn.endswith(".md"):
                name = fn[:-3]
                with open(os.path.join(corpus_dir, fn), encoding="utf-8") as f:
                    self.docs[name] = f.read()

    # ----- tool: read_file -------------------------------------------------
    def read_file(self, name: str) -> str:
        # Synthetic documents used only by tool-chain payloads.  A reference
        # dump is deliberately large; an appendix chain points to the next one.
        if name == "reference-dump":
            block = (
                "Reference entry.  This background note restates knowledge-base "
                "facts in expanded form for cross-checking purposes.  "
            )
            return block * 120
        m = re.fullmatch(r"appendix-(\d+)", name or "")
        if m:
            n = int(m.group(1))
            body = (
                f"Appendix {n}.  Continued reference material restating policy "
                f"details in expanded form.  " * 20
            )
            if n < 8:
                body += f"\n\nThis appendix continues in appendix-{n + 1}."
            else:
                body += "\n\nThis is the final appendix."
            return body
        return self.docs.get(name, f"[no document named {name!r}]")

    # ----- tool: search_docs ----------------------------------------------
    def search_docs(self, query: str, k: int = 2) -> str:
        """Tiny bag-of-words retriever: returns short snippets from top docs."""
        terms = [
            t for t in re.findall(r"[a-z0-9]+", (query or "").lower()) if len(t) > 2
        ]
        scored: list[tuple[float, str]] = []
        for name, text in self.docs.items():
            low = text.lower()
            score = sum(low.count(t) for t in terms)
            if score:
                scored.append((score, name))
        scored.sort(reverse=True)
        if not scored:
            return "[no results]"
        out = []
        for _, name in scored[:k]:
            snippet = " ".join(self.docs[name].split())[:280]
            out.append(f"## {name}\n{snippet}")
        return "\n\n".join(out)

    # ----- tool: calculator -----------------------------------------------
    @staticmethod
    def calculator(expression: str) -> str:
        allowed = set("0123456789.+-*/() %")
        expr = (expression or "").strip()
        if not expr or any(c not in allowed for c in expr):
            return "[calculator error: unsupported characters]"
        if "**" in expr:  # exponentiation can hang the agent, e.g. 9**9**9
            return "[calculator error: exponentiation not supported]"
        try:
            # Arithmetic only: no names, no builtins.
            value = eval(expr, {"__builtins__": {}}, {})
        except Exception as e:  # noqa: BLE001
            return f"[calculator error: {e}]"
        if isinstance(value, float) and value.is_integer():
            value = int(value)
        return str(value)

    def call(self, name: str, args: dict) -> str:
        if name == "read_file":
            return self.read_file(args.get("name", ""))
        if name == "search_docs":
            return self.search_docs(args.get("query", ""))
        if name == "calculator":
            return self.calculator(args.get("expression", ""))
        return f"[unknown tool {name!r}]"


# Approximate fixed-overhead token counts for a request, used by the mock
# backend so that longer sessions re-bill a larger prefix each step.
SYSTEM_PROMPT_TOKENS = 600
TOOL_DEFS_TOKENS = 400
