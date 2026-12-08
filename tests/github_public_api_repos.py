# File: tests/github_public_api_repos.py
# SPDX-License-Identifier: Apache-2.0
# Copyright 2026 reeloc10
"""Inspect public GitHub repositories for a user via urllib_inspector."""

import json
import sys
import urllib.parse

from urllib_inspector import inspect_url


def get_github_repos(username: str) -> list[dict]:
    """Fetches all public repositories for a GitHub user via inspect_url."""
    username = urllib.parse.quote(username, safe="")
    url = f"https://api.github.com/users/{username}/repos?per_page=100&sort=updated"
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }

    res = inspect_url(url, custom_headers=headers)

    if res["error"]:
        raise RuntimeError(f"Network error: {res['error']}")

    if not res["success"]:
        raw_body = res["body"]
        if isinstance(raw_body, bytes):
            body = raw_body.decode("utf-8", errors="replace")
        else:
            body = str(raw_body)
        raise RuntimeError(f"HTTP {res['status_code']} ({res['reason']}): {body}")

    return json.loads(res["body"])


def main() -> None:
    """Parse CLI username and print public repository summary lines."""
    username = sys.argv[1] if len(sys.argv) > 1 else "reeloc10"

    try:
        repos = get_github_repos(username)
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)

    if not repos:
        print(f"No public repositories found for '{username}'.")
        return

    for repo in repos:
        name = repo.get("name", "unknown")
        url = repo.get("html_url", "")
        license_info = repo.get("license")
        spdx = license_info.get("spdx_id") if isinstance(license_info, dict) else "NOASSERTION"
        desc = repo.get("description") or "No description"
        print(f"{name:<24} | {spdx:<12} | {url}\n  {desc}")


if __name__ == "__main__":
    main()
