#!/usr/bin/env python3
"""Create a YouTube upload refresh token from a downloaded Google Desktop OAuth file.

Run:
  python -m pip install --user google-auth-oauthlib
  python scripts/get_youtube_refresh_token.py "/path/to/client_secret_....json"

The OAuth credentials and refresh token are never written to this repository.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Authorize the Social Auto Poster to upload YouTube videos."
    )
    parser.add_argument("credentials", help="Path to the downloaded Google OAuth Desktop JSON file")
    args = parser.parse_args()

    credentials_path = Path(args.credentials).expanduser()
    if not credentials_path.is_file():
        print(f"Credentials file not found: {credentials_path}", file=sys.stderr)
        return 2

    flow = InstalledAppFlow.from_client_secrets_file(str(credentials_path), SCOPES)
    print("A Google authorization page will open. Sign in to the YouTube channel account")
    print("that should own the Shorts, review the permission, and approve it.")
    print("The browser will return to this computer after authorization.\n")

    credentials = flow.run_local_server(
        host="localhost",
        port=0,
        authorization_prompt_message="",
        success_message="Authorization complete. You may close this browser tab.",
        open_browser=True,
        access_type="offline",
        prompt="consent",
    )

    if not credentials.refresh_token:
        print(
            "Google did not return a refresh token. Revoke this app's access in your "
            "Google Account permissions, then run this script again.",
            file=sys.stderr,
        )
        return 3

    print("\nREFRESH TOKEN (keep this private; do not send it in chat):")
    print(credentials.refresh_token)
    print("\nAdd this value in GitHub repository Settings → Secrets and variables → Actions")
    print("as a repository secret named YOUTUBE_REFRESH_TOKEN.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
