"""Fetch four station schedules and safely generate DJ promotion previews."""
from __future__ import annotations
import json, logging, os, re
from datetime import datetime, timedelta, timezone
from pathlib import Path
import requests
from PIL import Image
from app.media import render_promo, render_reel
from app.schedule import normalize_schedule, ScheduleSchemaError

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "stations.json"
OUTPUT_DIR = ROOT / "output"
LOG = logging.getLogger("social-poster")
SESSION = requests.Session()
SESSION.headers.update({"Accept": "application/json", "User-Agent": "91.3-Ayclt-FM-Social-Auto-Poster/1.0"})

def load_config() -> dict:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))

def auth_headers() -> dict:
    key = os.getenv("AZURACAST_API_KEY", "").strip()
    return {"Authorization": f"Bearer {key}"} if key else {}

def api_get(base_url: str, path: str, *, expect_json: bool = True):
    response = SESSION.get(f"{base_url.rstrip('/')}/{path.lstrip('/')}",
                           headers=auth_headers(), timeout=30)
    response.raise_for_status()
    return response.json() if expect_json else response

def safe_slug(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug[:64] or "dj-show"

def streamer_name(streamers: list, streamer_id: str, fallback: str) -> str:
    for streamer in streamers:
        if isinstance(streamer, dict) and str(streamer.get("id", "")) == streamer_id:
            return str(streamer.get("display_name") or streamer.get("streamer_username") or fallback).strip()
    return fallback.strip()

def fetch_streamer_art(base_url: str, station_id: str, streamer_id: str, destination: Path) -> bool:
    try:
        response = api_get(base_url, f"api/station/{station_id}/streamer/{streamer_id}/art", expect_json=False)
        if not response.headers.get("Content-Type", "").lower().startswith("image/") or not response.content:
            LOG.warning("Streamer %s artwork endpoint did not return an image; skipping.", streamer_id)
            return False
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_bytes(response.content)
        with Image.open(destination) as image:
            image.verify()
        return True
    except (requests.RequestException, OSError, ValueError) as exc:
        LOG.warning("Could not retrieve artwork for streamer %s: %s", streamer_id, exc)
        destination.unlink(missing_ok=True)
        return False

def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    config = load_config()
    base_url = config["azuracast_base_url"]
    now = datetime.now(timezone.utc)
    window_minutes = max(1, min(180, int(os.getenv("PROMO_WINDOW_MINUTES", "30"))))
    cutoff = now + timedelta(minutes=window_minutes)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    generated, failed = 0, False
    for station in config["stations"]:
        if not station.get("enabled", True):
            continue
        name, station_id = station["name"], station["station_id"]
        try:
            payload = api_get(base_url, f"api/station/{station_id}/schedule")
            schedule = normalize_schedule(payload)
            LOG.info("%s [%s]: received %d schedule entries.", name, station_id, len(payload))
            try:
                streamers = api_get(base_url, f"api/station/{station_id}/streamers")
                if not isinstance(streamers, list):
                    streamers = []
            except requests.RequestException as exc:
                LOG.warning("%s: streamer directory unavailable; using schedule names: %s", name, exc)
                streamers = []
            for item in schedule:
                if item["start"] < now - timedelta(minutes=2) or item["start"] > cutoff:
                    continue
                dj_name = streamer_name(streamers, item["streamer_id"], item["title"])
                if not dj_name:
                    LOG.warning("%s: streamer %s has no display name; skipping.", name, item["streamer_id"])
                    continue
                event_key = f"{station['key']}-{item['schedule_id']}-{int(item['start'].timestamp())}"
                event_dir = OUTPUT_DIR / safe_slug(event_key)
                art_path = event_dir / "dj-artwork.img"
                if not fetch_streamer_art(base_url, station_id, item["streamer_id"], art_path):
                    continue
                png_path, mp4_path = event_dir / "promotion.png", event_dir / "reel-preview.mp4"
                render_promo(station_name=name, show_title=dj_name, start=item["start"],
                             dj_image=art_path, output=png_path,
                             listening_url=station["public_listening_url"])
                has_video = render_reel(png_path, mp4_path)
                metadata = {
                    "station": name, "station_id": station_id, "streamer_id": item["streamer_id"],
                    "dj_name": dj_name, "schedule_id": item["schedule_id"],
                    "start_utc": item["start"].isoformat(), "end_utc": item["end"].isoformat(),
                    "listening_url": station["public_listening_url"],
                    "image": str(png_path.relative_to(ROOT)),
                    "reel_preview": str(mp4_path.relative_to(ROOT)) if has_video else None,
                    "publishing": "disabled",
                }
                (event_dir / "promotion.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
                generated += 1
                LOG.info("Generated preview: %s — %s (%s)", name, dj_name, item["start"].isoformat())
        except (requests.RequestException, ValueError, ScheduleSchemaError) as exc:
            failed = True
            LOG.error("%s [%s]: schedule processing failed: %s", name, station_id, exc)
    LOG.info("Preview run complete: %d promotion(s) generated. Social publishing remains disabled.", generated)
    return 1 if failed else 0

if __name__ == "__main__":
    raise SystemExit(main())
