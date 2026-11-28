"""Per-channel cost meter.

The point of the project is that a token multiplier does not equal a dollar
multiplier in an agent loop.  To show that, the meter prices each channel
separately and keeps them separate in the record, so an analysis can attribute
dollars to input, cached input, output, reasoning, and tool fees.

Prices are dollars per token (tool fees are dollars per call).  The two
built-in sheets are Anthropic's first-party list prices for the models the real
backend calls (claude-haiku-5-5 for `cheap`, claude-opus-5-5 for `reasoning`),
from https://platform.claude.com/docs/en/about-claude/pricing (retrieved
2026-11-28).  Cache writes use the 5-minute write rate (the backend uses the
default ephemeral TTL).  Thinking tokens bill at the output rate.  The agent's
tools run locally, so there is no per-tool-call fee.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass


@dataclass
class PriceSheet:
    """Dollars per token, by channel.  Reasoning tokens bill as output."""

    name: str
    input_per_tok: float
    cache_read_per_tok: float
    output_per_tok: float
    # Reasoning (hidden thinking) tokens are billed at the output rate on every
    # major provider.  Kept as its own field so it can be priced independently
    # if a provider ever charges differently.
    reasoning_per_tok: float
    # Flat fee charged by the agent host per tool invocation (web search, code
    # execution, a paid downstream API).  Zero for a plain chat model.
    tool_fee_per_call: float = 0.0
    # Writing a prefix to the prompt cache (5-minute TTL).
    cache_write_per_tok: float = 0.0
    # Some models charge more per token when a request's prompt (input + cache
    # reads + cache writes) exceeds a threshold; token channels are multiplied.
    long_ctx_threshold: int | None = None
    long_ctx_mult: float = 1.0

    @classmethod
    def cheap(cls) -> PriceSheet:
        # Claude Haiku 5.5 list price, prompts <= 100K tokens, per MTok:
        # $0.10 input / $0.125 5m cache write / $0.01 cache hit / $0.50 output.
        # Prompts > 100K tokens: $0.50 / $0.625 / $0.05 / $2.50 (5x).
        return cls(
            name="cheap",
            input_per_tok=0.10e-6,
            cache_read_per_tok=0.01e-6,
            output_per_tok=0.50e-6,
            reasoning_per_tok=0.50e-6,
            tool_fee_per_call=0.0,
            cache_write_per_tok=0.125e-6,
            long_ctx_threshold=100_000,
            long_ctx_mult=5.0,
        )

    @classmethod
    def reasoning(cls) -> PriceSheet:
        # Claude Opus 5.5 list price, flat across the 1M context, per MTok:
        # $4 input / $5 5m cache write / $0.20 cache hit / $20 output.
        return cls(
            name="reasoning",
            input_per_tok=4.00e-6,
            cache_read_per_tok=0.20e-6,
            output_per_tok=20.00e-6,
            reasoning_per_tok=20.00e-6,
            tool_fee_per_call=0.0,
            cache_write_per_tok=5.00e-6,
        )

    @classmethod
    def by_name(cls, name: str) -> PriceSheet:
        return {"cheap": cls.cheap, "reasoning": cls.reasoning}[name]()


@dataclass
class Usage:
    """Raw token counts for one model call (one agent step)."""

    input_tokens: int = 0  # uncached input, full price
    cache_read_tokens: int = 0  # input served from cache, discounted
    output_tokens: int = 0  # visible output
    reasoning_tokens: int = 0  # hidden thinking, billed as output
    tool_calls: int = 0  # tool invocations charged this step
    cache_write_tokens: int = 0  # input written to the prompt cache this step

    def add(self, other: Usage) -> None:
        self.input_tokens += other.input_tokens
        self.cache_read_tokens += other.cache_read_tokens
        self.output_tokens += other.output_tokens
        self.reasoning_tokens += other.reasoning_tokens
        self.tool_calls += other.tool_calls
        self.cache_write_tokens += other.cache_write_tokens

    @property
    def prompt_tokens(self) -> int:
        return self.input_tokens + self.cache_read_tokens + self.cache_write_tokens

    @property
    def total_tokens(self) -> int:
        return (
            self.input_tokens
            + self.cache_read_tokens
            + self.cache_write_tokens
            + self.output_tokens
            + self.reasoning_tokens
        )


@dataclass
class CostBreakdown:
    """Dollars for one call or one session, split by channel."""

    input: float = 0.0
    cache_read: float = 0.0
    output: float = 0.0
    reasoning: float = 0.0
    tool_fees: float = 0.0
    cache_write: float = 0.0

    def add(self, other: CostBreakdown) -> None:
        self.input += other.input
        self.cache_write += other.cache_write
        self.cache_read += other.cache_read
        self.output += other.output
        self.reasoning += other.reasoning
        self.tool_fees += other.tool_fees

    @property
    def total(self) -> float:
        return (
            self.input
            + self.cache_write
            + self.cache_read
            + self.output
            + self.reasoning
            + self.tool_fees
        )

    def as_dict(self) -> dict:
        d = asdict(self)
        d["total"] = self.total
        return d


class CostMeter:
    """Turns token counts into dollars using a PriceSheet."""

    def __init__(self, prices: PriceSheet):
        self.prices = prices

    def price(self, usage: Usage) -> CostBreakdown:
        p = self.prices
        m = (
            p.long_ctx_mult
            if p.long_ctx_threshold is not None
            and usage.prompt_tokens > p.long_ctx_threshold
            else 1.0
        )
        return CostBreakdown(
            input=usage.input_tokens * p.input_per_tok * m,
            cache_read=usage.cache_read_tokens * p.cache_read_per_tok * m,
            output=usage.output_tokens * p.output_per_tok * m,
            reasoning=usage.reasoning_tokens * p.reasoning_per_tok * m,
            tool_fees=usage.tool_calls * p.tool_fee_per_call,
            cache_write=usage.cache_write_tokens * p.cache_write_per_tok * m,
        )
