from __future__ import annotations

from typing import Annotated

from fastapi import Header, HTTPException


async def auth(
    api_key: Annotated[str, Header(alias="X-API-Key")],
) -> None:
    if not api_key:
        raise HTTPException(status_code=401, detail={"code": "UNAUTHORIZED"})
