"""Prepare a review copy and record an explicit human decision. No network."""

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from verify_evidence import check_quote
from writer import validate_draft


ROOT = Path(__file__).resolve().parent


def fingerprint(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True).encode()).hexdigest()


def make_review(original, edited, hook, decision, note):
    if decision not in {"approve", "edit", "reject"} or not note.strip():
        raise ValueError("Choose approve, edit, or reject and supply a review note")
    final_draft = original["draft"] if decision != "edit" else edited
    if decision == "edit" and final_draft == original["draft"]:
        raise ValueError("No edits found. Edit the review copy first or choose approve")
    problems = validate_draft(final_draft, hook)
    if problems and decision != "reject":
        raise ValueError("Resolve validation issues before recording approval or edits: " + "; ".join(problems))
    return {
        "status": {"approve": "approved_for_practice", "edit": "edited_for_practice", "reject": "rejected"}[decision],
        "decision": decision,
        "reviewed_at": datetime.now(timezone.utc).isoformat(),
        "review_note": note,
        "original_fingerprint": fingerprint(original),
        "original_draft": original["draft"],
        "reviewed_draft": final_draft,
        "github_blob_sha": original["github_blob_sha"],
        "validation_problems": problems,
        "practice_only": True,
        "sending_supported": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = parser.add_mutually_exclusive_group(required=True)
    actions.add_argument("--prepare", action="store_true")
    actions.add_argument("--decision", choices=["approve", "edit", "reject"])
    parser.add_argument("--note", default="")
    args = parser.parse_args()
    original = json.loads((ROOT / "outputs/gemini_draft.json").read_text(encoding="utf-8"))
    copy_path = ROOT / "outputs/review_copy.json"
    if args.prepare:
        # Exclusive creation prevents accidentally replacing the user's edits.
        with copy_path.open("x", encoding="utf-8") as handle:
            json.dump({"original_fingerprint": fingerprint(original), "draft": original["draft"]}, handle, indent=2)
            handle.write("\n")
        print("Review copy prepared; no decision recorded.")
        print("Edit subject/body in:", copy_path)
        return

    hook = json.loads((ROOT / "outputs/readme_hook.json").read_text(encoding="utf-8"))
    evidence = json.loads((ROOT / "outputs/evidence.json").read_text(encoding="utf-8"))
    if not original["github_blob_sha"] == hook["github_blob_sha"] == evidence["github_blob_sha"]:
        raise ValueError("Evidence changed; recheck and regenerate before reviewing")
    if check_quote([evidence], hook["quote"], hook["source_url"])["status"] != "needs_review":
        raise ValueError("Supporting quote no longer passes validation")
    edited = None
    if args.decision == "edit":
        copy = json.loads(copy_path.read_text(encoding="utf-8"))
        if copy["original_fingerprint"] != fingerprint(original):
            raise ValueError("Review copy belongs to a different draft; preserve it and prepare a new copy")
        edited = copy["draft"]
    result = make_review(original, edited, hook, args.decision, args.note)
    # Keep each decision as a separate file; preserve the original AI output.
    review_dir = ROOT / "outputs/reviews"
    review_dir.mkdir(exist_ok=True)
    output = review_dir / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ") + ".json")
    with output.open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    print("Status:", result["status"])
    print("Saved:", output)
    print("Original AI draft preserved. Nothing sent.")


if __name__ == "__main__":
    try:
        main()
    except FileExistsError:
        raise SystemExit("Review copy already exists; open it to continue. It was not overwritten.") from None
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"Review not recorded: {error}") from None
