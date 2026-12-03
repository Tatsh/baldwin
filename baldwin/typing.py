"""Typing helpers."""
from __future__ import annotations

from typing import NotRequired, TypedDict


class _BaldwinBaldwin(TypedDict):
    prettier_config: NotRequired[str]
    """Path to a Prettier configuration file."""
    push_remotes: NotRequired[list[str]]
    """Remotes to push to after each automatic commit."""


class BaldwinConfigContainer(TypedDict):
    """Container for Baldwin configuration."""
    baldwin: NotRequired[_BaldwinBaldwin]
