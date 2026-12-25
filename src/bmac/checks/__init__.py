"""Validation rules that need the whole collection, not one node at a time."""

from __future__ import annotations

from bmac.checks._links import MissingToolError, check_links
from bmac.checks._rules import check

__all__ = ["MissingToolError", "check", "check_links"]
