from __future__ import annotations

from typing import NewType
from uuid import UUID

from pydantic import ConfigDict

PaymentId = NewType("PaymentId", UUID)

BASE_ENTITY_CONFIG = ConfigDict(
    str_strip_whitespace=True,
    extra="forbid",
    validate_assignment=True,
)
