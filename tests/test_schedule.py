from datetime import timezone
from app.schedule import normalize_entry, normalize_schedule, ScheduleSchemaError

def test_normalizes_documented_azuracast_streamer_event():
    item = normalize_entry({
        "id": 9, "type": "streamer", "title": "DJ WolfDen",
        "start_timestamp": 1790000000, "end_timestamp": 1790003600,
        "start": "2026-09-21T00:53:20-05:00",
        "end": "2026-09-21T01:53:20-05:00",
        "has_custom_art": True, "is_now": False,
    })
    assert item["schedule_id"] == "9"
    assert item["streamer_id"] == "9"
    assert item["title"] == "DJ WolfDen"
    assert item["start"].tzinfo == timezone.utc
    assert item["has_custom_art"] is True

def test_accepts_explicit_streamer_id_and_iso_dates():
    item = normalize_entry({
        "id": 44, "type": "streamer", "streamer_id": 3,
        "title": "Morning Show",
        "start": "2026-12-30T09:00:00-06:00",
        "end": "2026-12-30T10:00:00-06:00",
        "has_custom_art": True,
    })
    assert item["streamer_id"] == "3"
    assert item["title"] == "Morning Show"
    assert item["start"].hour == 15

def test_skips_playlists_and_streamer_events_without_clear_time_bounds():
    assert normalize_entry({"id": 1, "type": "playlist", "start": 100, "end": 200}) is None
    assert normalize_entry({"id": 2, "type": "streamer", "start": "2026-12-30", "end": 200}) is None

def test_rejects_non_array_schedule():
    try:
        normalize_schedule({"data": []})
    except ScheduleSchemaError:
        pass
    else:
        raise AssertionError("Expected ScheduleSchemaError")
