"""dowguard: a denial-of-wallet measurement and defense framework for metered LLM agents.

Built for CS787 (AI and Cybersecurity).  The framework runs a small tool-using
agent on a set of tasks, injects cost-inflation payloads, measures the dollar
cost of each session with a per-channel cost meter, and evaluates defenses by
replaying the logged session traces offline.
"""

__version__ = "0.1.0"
