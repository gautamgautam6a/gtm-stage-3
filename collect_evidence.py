"""Collect one README from the owner's public practice repository."""

import base64
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parent
REPOSITORY = "gautamgautam6a/gtm-stage-2"
API_URL = f"https://api.github.com/repos/{REPOSITORY}/readme"


def main():
    request = Request(API_URL, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "stage3-personalization-practice",
    })
    with urlopen(request, timeout=20) as response:
        data = json.load(response)
    if data.get("encoding") != "base64":
        raise ValueError("Expected a base64-encoded README")
    content = base64.b64decode(data["content"])
    text = content.decode("utf-8")
    if not text.strip():
        raise ValueError("README is empty")
    blob_sha = hashlib.sha1(b"blob " + str(len(content)).encode() + b"\0" + content).hexdigest()
    if blob_sha != data["sha"]:
        raise ValueError("README content does not match GitHub's identifier")
    evidence = {
        "repository": REPOSITORY,
        "source_type": "github_readme",
        "source_url": data["html_url"],
        "api_url": API_URL,
        "github_blob_sha": blob_sha,
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "scope": "README statement, not independent verification of project behavior",
        "text": text,
    }
    output = ROOT / "outputs" / "evidence.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(evidence, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print("PASS: fetched README and verified its content identifier")
    print("Source:", evidence["source_url"])
    print("Characters:", len(text))
    print("Saved:", output)


if __name__ == "__main__":
    try:
        main()
    except (HTTPError, URLError, TimeoutError, ValueError, KeyError, OSError) as error:
        raise SystemExit(f"Evidence collection failed: {error}") from None
