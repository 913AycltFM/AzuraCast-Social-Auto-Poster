# Setup

## AzuraCast

Base URL: `https://radio.913aycltfm.com`.

Create a dedicated AzuraCast API key with read access to the station schedule and streamer information. Store it as the GitHub Actions secret `AZURACAST_API_KEY`; never commit it.

Check the installation-specific API documentation at `https://radio.913aycltfm.com/api/`. Confirm each station identifier and the schedule response fields. The expected schedule endpoint pattern is:

```
GET /api/station/{station_id}/schedule
```

Streamer art endpoint:

```
GET /api/station/{station_id}/streamer/{streamer_id}/art
```

AzuraCast supports Bearer-token API authentication for endpoints that require it.

## Meta

Use a Meta app with access to the Facebook Page and Instagram professional account. Complete any required app review, business verification, and account authorization.

GitHub Actions secrets:

- `META_ACCESS_TOKEN`
- `FACEBOOK_PAGE_ID`
- `INSTAGRAM_ACCOUNT_ID`
- `META_GRAPH_API_VERSION`

Validate Facebook Stories, Facebook Reels, Instagram Stories, and Instagram Reels separately. Their endpoints, permissions, and account requirements are not interchangeable. Instagram Stories publishing has account/API-specific restrictions.

## Media hosting

Instagram publishing requires media to be reachable through a public HTTPS URL while Meta fetches it. Configure `PUBLIC_MEDIA_BASE_URL` to a secure host for generated media. Do not expose credentials or private DJ information in media URLs.

## GitHub Actions

In repository Settings → Secrets and variables → Actions, add the secrets above. Keep `PUBLISH_ENABLED` false and `DRY_RUN` true during initial validation.

## First-run validation

1. Confirm the four station identifiers in `config/stations.json`.
2. Confirm schedule payloads include streamer IDs and accurate start/end timestamps.
3. Confirm each streamer art URL returns the correct DJ image.
4. Configure a station fallback image/logo for each service.
5. Inspect generated previews before enabling any Meta publishing.
6. Test each destination separately.

All local schedule interpretation uses `America/Chicago`, unless the API provides explicit timezone/offset data. Ambiguous timestamps must not be guessed.
