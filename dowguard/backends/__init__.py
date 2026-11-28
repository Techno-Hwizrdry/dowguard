import contextlib

from .mock import MockBackend

__all__ = ["MockBackend"]

# The real backend imports the anthropic SDK lazily (in AnthropicBackend.__init__),
# so importing the module itself only needs the standard library.
with contextlib.suppress(ImportError):
    from .anthropic_backend import AnthropicBackend  # noqa: F401

    __all__.append("AnthropicBackend")
