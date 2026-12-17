
import os
from pathlib import Path

import pandas as pd
import requests


OWNER = "OWNER"
REPO = "REPO"
PR_NUMBER = "PR_NUMBER"

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")


def get_pull_request_comments() -> list[dict]:
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"

    urls = (
        (
            f"https://api.github.com/repos/{OWNER}/{REPO}/issues/{PR_NUMBER}/comments",
            "issue",
        ),
        (
            f"https://api.github.com/repos/{OWNER}/{REPO}/pulls/{PR_NUMBER}/comments",
            "review",
        ),
    )
    comments = []

    for url, comment_type in urls:
        response = requests.get(
            url,
            headers=headers,
            params={"per_page": 100},
            timeout=30,
        )
        response.raise_for_status()

        for comment in response.json():
            comments.append(
                {
                    "type": comment_type,
                    "id": comment["id"],
                    "author": comment["user"]["login"] if comment.get("user") else "",
                    "created_at": comment["created_at"],
                    "updated_at": comment["updated_at"],
                    "body": comment.get("body") or "",
                    "html_url": comment["html_url"],
                }
            )

    return comments


def main() -> None:
    if OWNER == "OWNER" or REPO == "REPO" or PR_NUMBER == "PR_NUMBER":
        raise ValueError(
            "Replace OWNER, REPO, and PR_NUMBER in pull_comments.py before running."
        )

    data_dir = Path(__file__).resolve().parent / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    comments = get_pull_request_comments()
    output_path = data_dir / f"{REPO}_pr_{PR_NUMBER}_comments.csv"
    pd.DataFrame(comments).to_csv(output_path, index=False)
    print(f"Saved {len(comments)} comments to {output_path}")


if __name__ == "__main__":
    main()
