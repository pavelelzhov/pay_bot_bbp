from __future__ import annotations


def parse_start_ref(payload: str | None) -> int | None:
    if not payload:
        return None
    if payload.startswith("ref_"):
        value = payload[4:]
        return int(value) if value.isdigit() else None
    return int(payload) if payload.isdigit() else None
