"""Safe starter entry point: checks each station's AzuraCast schedule."""
from __future__ import annotations

import json
import logging
import os
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "stations.json"
LOG = logging.getLogger("social-poster")


def load_config() -> dict:
    return json.loads(CONFIG_PATH.read_text(encoding="utf-8"))


def fetch_schedule(base_url: str, station_id: str, api_key: str | None) -> object:
    url = f"{base_url.rstrip('/')}/api/station/{station_id}/schedule"
    headers = {"Accept": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    response = requests.get(url, headers=headers, timeout=30)
    response.raise_for_status()
    return response.json()


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    config = load_config()
    base_url = config["azuracast_base_url"]
    api_key = os.getenv("AZURACAST_API_KEY")
    failed = False

    for station in config["stations"]:
        if not station.get("enabled", True):
            continue
        name, station_id = station["name"], station["station_id"]
        try:
            payload = fetch_schedule(base_url, station_id, api_key)
            count = len(payload) if isinstance(payload, list) else "unknown (non-list response)"
            LOG.info("%s [%s]: schedule endpoint reachable; entries=%s", name, station_id, count)
            if not isinstance(payload, list):
                LOG.warning("Schedule schema has not yet been normalized; no content will be generated.")
            LOG.debug("Schedule payload: %s", json.dumps(payload)[:5000])
        except requests.RequestException as exc:
            failed = True
            LOG.error("%s [%s]: schedule request failed: %s", name, station_id, exc)

    LOG.info("Dry-run mode: no social content has been published.")
    if os.getenv("PUBLISH_ENABLED", "false").lower() == "true":
        LOG.warning("Publishing is intentionally unavailable in this foundation build.")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
