"""Check a manually selected README quote before offering it to the writer."""

import json
from pathlib import Path

from verify_evidence import check_quote


ROOT = Path(__file__).resolve().parent
QUOTE = "Reusing the ID produces a `duplicate` response and skips the alert decision."
OBSERVATION = (
    "Your Stage 2 README describes returning a duplicate response and skipping "
    "the alert decision when an event ID is reused."
)


def main():
    evidence = json.loads((ROOT / "outputs/evidence.json").read_text(encoding="utf-8"))
    result = check_quote([evidence], QUOTE, evidence["source_url"])
    output_record = {
        **result,
        "selection_method": "manual_practice_example_no_model_call",
        "quote": QUOTE,
        "source_url": evidence["source_url"],
        "github_blob_sha": evidence["github_blob_sha"],
        "evidence_collected_at": evidence["collected_at"],
        "human_review_required": True,
    }
    if result["status"] == "needs_review":
        output_record["proposed_observation"] = OBSERVATION
        output_record["practice_offer"] = "A free checklist for testing webhook retries and duplicate-event handling."
        output_record["offer_status"] = "idea_only_checklist_not_created"
        output_record["manual_fit_assessment"] = (
            "The checklist topic relates to the documented behavior. "
            "There is no evidence of a defect, missing tests, or a need for help."
        )
    output = ROOT / "outputs/readme_hook.json"
    output.write_text(json.dumps(output_record, indent=2) + "\n", encoding="utf-8")
    print("Status:", result["status"])
    print("Reason:", result["reason"])
    print("Quote:", QUOTE)
    if "proposed_observation" in output_record:
        print("Observation:", OBSERVATION)
        print("Practice offer:", output_record["practice_offer"])
    print("Saved:", output)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise SystemExit(f"README check failed: {error}") from None
