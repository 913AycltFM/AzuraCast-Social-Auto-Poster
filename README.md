# AzuraCast Social Auto Poster

Automatically creates and publishes DJ show promotions, Stories, and Reels to Facebook and Instagram using AzuraCast schedules and DJ profile images across all four 91.3 Ayclt FM stations.

## Stations

- Main — `91.3_ayclt_fm`
- HD2 — `91.3_ayclt_fm_hd2`
- HD3 — `91.3_ayclt_fm_hd3`
- HD4 — `91.3_ayclt_fm_hd4`

Station identifiers are configurable in `config/stations.json`; verify the exact identifiers against your AzuraCast installation's API documentation before enabling publishing.

## Planned publishing

- Upcoming-show announcement (default: 24 hours before)
- Reminder Story (default: 1 hour before)
- Live-now Story (when the scheduled show starts)
- Short vertical promotional Reel

Each station is processed independently. The scheduled streamer ID is used to request that streamer's own AzuraCast artwork from `/api/station/{station_id}/streamer/{streamer_id}/art`. If artwork is missing, the renderer must use that station's fallback artwork and log a warning; it must never silently substitute another DJ's photo.

## Safety-first setup

The first run is dry-run by default. No social content is published until platform credentials and account permissions have been configured and publishing has been deliberately enabled.

1. Follow [docs/SETUP.md](docs/SETUP.md).
2. Verify station identifiers and artwork/logo URLs in `config/stations.json`.
3. Run the workflow manually in dry-run mode and inspect generated previews.
4. Enable publishing only after reviewing previews and validating each Meta destination.

## Platform requirements

Meta publishing APIs have account-type, permission, media-hosting, and endpoint requirements. Instagram Stories availability differs by API/login configuration and account type. Review [Meta's Instagram publishing documentation](https://developers.facebook.com/docs/instagram-platform/content-publishing/) and [AzuraCast API documentation](https://azuracast.com/docs/developers/apis/). Instagram publishing requires publicly accessible media URLs.

## Current implementation status

This repository currently contains the safe project foundation and schedule-connectivity checker. Schedule-response parsing, image/video rendering, deduplication, and each Meta publishing destination still need to be implemented and tested against the live AzuraCast and Meta configurations. The GitHub Actions workflow is dry-run by default.
