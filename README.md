# AzuraCast Social Auto Poster

GitHub Actions automation for creating DJ show promotion previews from AzuraCast schedules across all four 91.3 Ayclt FM stations. The current stage generates downloadable PNG and MP4 previews; Facebook and Instagram publishing is not implemented or enabled yet.

## Stations

- Main — 91.3_ayclt_fm
- HD2 — 91.3_ayclt_fm_hd2
- HD3 — 91.3_ayclt_fm_hd3
- HD4 — 91.3_ayclt_fm_hd4

Station identifiers are configurable in config/stations.json. Verify the exact IDs against the live AzuraCast API before relying on the workflow.

## Current workflow

Every 15 minutes, GitHub Actions:

1. Checks the schedule endpoint for each enabled station.
2. Finds streamer schedule entries starting within the next 30 minutes.
3. Reads the streamer ID, display name, and custom-art flag from AzuraCast's documented streamer schedule event.
4. Downloads artwork using that exact station ID and streamer ID, and only when AzuraCast reports custom DJ artwork is present.
5. Generates a 1080 × 1920 branded PNG and a 12-second vertical MP4 preview.
6. Uploads the previews as a GitHub Actions artifact for 14 days.

If the schedule cannot be confidently linked to a streamer, or the streamer's own artwork cannot be retrieved, that promotion is skipped. The workflow never substitutes another DJ's photo.

## Station branding

- Brand: 91.3 Ayclt FM
- Slogan: La Marque TX #1 Hit Music Station
- Main listening page: https://www.913aycltfm.com/
- HD2: https://www.913aycltfm.com/913-Ayclt-FM-HD2
- HD3: https://www.913aycltfm.com/913-Ayclt-FM-HD3
- HD4: https://www.913aycltfm.com/913-Ayclt-FM-HD4

## Setup and validation

See docs/SETUP.md. The AzuraCast API key is optional for endpoints that are public on your installation; if required, add AZURACAST_API_KEY as a GitHub Actions secret. Never commit API keys or Meta tokens.

## Publishing roadmap

Meta publishing is a separate next stage. Facebook Page Reels, Facebook Stories, Instagram Reels, and Instagram Stories have different API requirements and permissions. Publishing will remain disabled until the destination-specific implementations are complete, tested, and explicitly configured. Instagram media hosting must be publicly reachable over HTTPS when Meta fetches it.

The repository currently does not post to social accounts, does not deploy media to a public host, and does not promise automatic publication. GitHub Actions is the only planned automation engine; no separate server or Raspberry Pi is required.
