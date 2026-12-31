"""Format adapters. Each one converts between text and the model, nothing else."""

from __future__ import annotations

from bmac.formats._protocols import Reader, Writer

__all__ = ["Reader", "Writer"]
