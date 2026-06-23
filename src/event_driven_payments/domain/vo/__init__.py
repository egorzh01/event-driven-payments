from __future__ import annotations

from pydantic import ConfigDict

BASE_VO_CONFIG = ConfigDict(
    str_strip_whitespace=True,
    extra="forbid",
    frozen=True,
)
