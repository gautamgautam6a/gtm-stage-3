"""Read recent commit messages from our own public practice repository."""

import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent
REPOSITORY = "gautamgautam6a/gtm-stage-2"
AUTHOR = "gautamgautam6a"


def recent_commits():
    now = datetime.now(timezone.utc)
    since = now - timedelta(days=30)
    params = urlencode({
        "author": AUTHOR,
        "since": since.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "until": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "per_page": 5,
    })
    api_url = f"https://api.github.com/repos/{REPOSITORY}/commits?{params}"
    request = Request(api_url, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "stage3-personalization-practice",
    })
    with urlopen(request, timeout=20) as response:
        commits = json.load(response)
    if not isinstance(commits, list):
        raise ValueError("Expected a list of commits from GitHub")

    evidence = []
    for item in commits:
        source_url = item["html_url"]
        if source_url != f"https://github.com/{REPOSITORY}/commit/{item['sha']}":
            raise ValueError("Unexpected commit source URL")
        message = item["commit"]["message"]
        if not isinstance(message, str) or not message.strip():
            raise ValueError("Expected a nonempty commit message")
        evidence.append({
            "source_type": "github_commit_message",
            "source_url": source_url,
            "commit_sha": item["sha"],
            "committed_at": item["commit"]["committer"]["date"],
            "text": message,
        })
    return {
        "repository": REPOSITORY,
        "author_filter": AUTHOR,
        "api_url": api_url,
        "collected_at": now.isoformat(),
        "lookback_days": 30,
        "limit": 5,
        "branch_scope": "default branch only",
        "scope": "Commit messages describe changes; behavior has not been independently tested.",
        "status": "collected" if evidence else "no_recent_evidence",
        "evidence": evidence,
    }


def main():
    result = recent_commits()
    output = ROOT / "outputs" / "commits.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("Status:", result["status"])
    print(f"Found {len(result['evidence'])} commits (up to 5, past 30 days, default branch).")
    for index, item in enumerate(result["evidence"], start=1):
        print(f"\n{index}. {item['text'].splitlines()[0]}")
        print(item["source_url"])
    print("\nSaved:", output)


if __name__ == "__main__":
    try:
        main()
    except (HTTPError, URLError, TimeoutError, ValueError, KeyError, TypeError, OSError) as error:
        raise SystemExit(f"Commit collection failed: {error}") from None
