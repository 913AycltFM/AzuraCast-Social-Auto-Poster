from datetime import timezone
from app.schedule import normalize_entry, normalize_schedule, ScheduleSchemaError

def test_normalizes_unix_timestamps_and_streamer_id():
    item = normalize_entry({"id": 44, "streamer_id": 9, "name": "Morning Show",
                            "start": 1790000000, "end": 1790003600, "is_now": False})
    assert item["schedule_id"] == "44"
    assert item["streamer_id"] == "9"
    assert item["title"] == "Morning Show"
    assert item["start"].tzinfo == timezone.utc

def test_accepts_nested_streamer_and_iso_dates():
    item = normalize_entry({"streamer": {"id": 3, "display_name": "DJ Example"},
                            "start": "2026-12-30T09:00:00-06:00",
                            "end": "2026-12-30T10:00:00-06:00"})
    assert item["streamer_id"] == "3"
    assert item["title"] == "DJ Example"
    assert item["start"].hour == 15

def test_skips_entries_without_streamer_or_clear_time_bounds():
    assert normalize_entry({"id": 1, "start": 100, "end": 200}) is None
    assert normalize_entry({"streamer_id": 2, "start": "2026-12-30", "end": 200}) is None

def test_rejects_non_array_schedule():
    try:
        normalize_schedule({"data": []})
    except ScheduleSchemaError:
        pass
    else:
        raise AssertionError("Expected ScheduleSchemaError")
