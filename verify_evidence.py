"""Check saved quotations offline. This does not prove relevance or behavior."""

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parent
GENERIC_MESSAGES = {"initial commit", "initial commit for gtm stage 2"}


def check_quote(evidence, quote, source_url):
    if not isinstance(quote, str) or not quote.strip():
        return {"status": "rejected", "reason": "empty_quote"}
    sources = [item for item in evidence if item["source_url"] == source_url]
    if not sources:
        return {"status": "rejected", "reason": "unknown_source_url"}
    if not any(quote in item["text"] for item in sources):
        return {"status": "rejected", "reason": "quote_not_in_source"}
    # A small, explicit rule for the generic messages we have encountered.
    # Other vague messages still need human judgment; this is not a relevance model.
    if all(item["text"].strip().casefold() in GENERIC_MESSAGES for item in sources):
        return {"status": "skipped", "reason": "generic_initial_commit_message"}
    return {"status": "needs_review", "reason": "quote_matches_relevance_not_verified"}


def main():
    collected = json.loads((ROOT / "outputs/commits.json").read_text(encoding="utf-8"))
    results = []
    for item in collected["evidence"]:
        # For this lesson, use the entire message as a candidate quote.
        # Later the model will propose shorter quotes for the same checker.
        quote = item["text"]
        result = check_quote(collected["evidence"], quote, item["source_url"])
        results.append({**result, "quote": quote, "source_url": item["source_url"]})
        print(f"{result['status'].upper()}: {quote}")
        print("Reason:", result["reason"])
    output = ROOT / "outputs/checked_evidence.json"
    output.write_text(json.dumps({
        "evidence_collected_at": collected["collected_at"],
        "status": "checked" if results else "no_evidence",
        "results": results,
        "human_review_required": True,
    }, indent=2) + "\n", encoding="utf-8")
    print("Saved:", output)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"Evidence check failed: {error}") from None
