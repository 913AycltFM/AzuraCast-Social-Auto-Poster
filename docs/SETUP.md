# Setup

## Current implementation status

The GitHub Actions workflow checks all four station schedules and creates preview assets for upcoming DJ shows when it can positively identify the scheduled streamer and retrieve that streamer's AzuraCast artwork. It does not publish to Facebook or Instagram yet. Social publishing remains intentionally disabled.

## AzuraCast

Base URL: https://radio.913aycltfm.com

Create a dedicated AzuraCast API key and store it as the GitHub Actions secret AZURACAST_API_KEY if your installation requires authentication. Never commit the key.

The workflow calls these API routes:

- GET /api/station/{station_id}/schedule
- GET /api/station/{station_id}/streamer/{streamer_id}/art

AzuraCast documents the streamer art route as the default artwork for a specific streamer/DJ. The app validates that the response is an image. If the route fails or returns invalid content, the show is skipped rather than using a different DJ's photo.

Confirm all station IDs in config/stations.json against your installation-specific API documentation at https://radio.913aycltfm.com/api/. The schedule endpoint returns streamer events with type=streamer, id (the streamer ID), title, start, end, and has_custom_art. The workflow uses that exact streamer ID for the artwork request. The current station values are the intended four station slugs, but must be validated against the live installation.

## Generated previews

Every 15 minutes, GitHub Actions looks for streamer schedule entries starting within the next 30 minutes. It creates:

- A 1080 × 1920 PNG promotion.
- A 12-second vertical MP4 preview when FFmpeg is available.

Previews are uploaded as a GitHub Actions artifact named social-promotion-previews and retained for 14 days. They are not publicly hosted.

## Run a preview

1. Open the repository on GitHub.
2. Select Actions.
3. Select AzuraCast Social Auto Poster.
4. Select Run workflow.
5. Open the completed run and download the social-promotion-previews artifact.

The workflow runs on a 15-minute schedule as well. A missing artifact usually means no qualifying show was found, or the DJ artwork could not be retrieved.

## Meta publishing (not implemented yet)

Facebook and Instagram publishing is a separate implementation stage. Meta permissions and supported publishing endpoints differ by destination and media type. Facebook Page Reels use the Page video_reels edge; Page video publishing requires a Page access token and permissions such as pages_manage_posts, pages_read_engagement, and pages_show_list. Instagram publishing requires an eligible professional account and the applicable content-publishing permission. Stories support must be verified independently for the account and API configuration.

Do not add Meta secrets or enable publishing until the destination-specific implementation is complete and tested. This stage performs no social publishing.
