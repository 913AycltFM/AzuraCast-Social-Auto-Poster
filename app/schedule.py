"""Normalize AzuraCast's documented schedule event schema."""
from __future__ import annotations
from datetime import datetime, timezone
from dateutil import parser as date_parser

class ScheduleSchemaError(ValueError):
    pass

def _timestamp(value: object) -> datetime | None:
    if isinstance(value, (int, float)):
        return datetime.fromtimestamp(value, tz=timezone.utc)
    if isinstance(value, str) and value.strip():
        try:
            parsed = date_parser.isoparse(value.strip())
            if parsed.tzinfo is None:
                return None
            return parsed.astimezone(timezone.utc)
        except (ValueError, OverflowError, OSError):
            return None
    return None

def _first(mapping: dict, *keys: str):
    for key in keys:
        value = mapping.get(key)
        if value not in (None, ""):
            return value
    return None

def normalize_entry(entry: object) -> dict | None:
    if not isinstance(entry, dict):
        return None
    # AzuraCast schedule events use type="streamer"; for those events, id is
    # the streamer ID (not a separate streamer_id property).
    event_type = str(entry.get("type", "")).lower()
    if event_type != "streamer":
        return None
    streamer = entry.get("streamer")
    if not isinstance(streamer, dict):
        streamer = {}
    streamer_id = _first(entry, "streamer_id", "streamerId")
    if streamer_id is None:
        streamer_id = _first(streamer, "id", "streamer_id")
    if streamer_id is None:
        streamer_id = entry.get("id")
    if streamer_id is None:
        return None
    start = _timestamp(_first(entry, "start", "start_timestamp", "timestamp_start", "start_time"))
    end = _timestamp(_first(entry, "end", "end_timestamp", "timestamp_end", "end_time"))
    if start is None or end is None or end <= start:
        return None
    title = _first(entry, "title", "name", "display_name")
    if title is None:
        title = _first(streamer, "display_name", "name", "streamer_username", "username")
    return {
        "schedule_id": str(_first(entry, "schedule_id", "id")),
        "streamer_id": str(streamer_id),
        "title": str(title or "").strip(),
        "start": start,
        "end": end,
        "is_now": bool(entry.get("is_now", False)),
        "has_custom_art": bool(entry.get("has_custom_art", False)),
        "raw_type": event_type,
    }

def normalize_schedule(payload: object) -> list[dict]:
    if not isinstance(payload, list):
        raise ScheduleSchemaError("Expected AzuraCast schedule endpoint to return a JSON array.")
    normalized = [item for item in (normalize_entry(row) for row in payload) if item]
    return sorted(normalized, key=lambda item: item["start"])
