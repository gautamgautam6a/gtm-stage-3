"""Run the evidence-to-review checks with a clearly labeled synthetic draft."""

import json
from pathlib import Path

from verify_evidence import check_quote
from writer import validate_draft


ROOT = Path(__file__).resolve().parent


def main():
    fixture = json.loads((ROOT / "fixtures/demo.json").read_text(encoding="utf-8"))
    hook = fixture["hook"]
    quote_check = check_quote(fixture["evidence"], hook["quote"], hook["source_url"])
    if quote_check["status"] != "needs_review":
        raise ValueError("Demo evidence failed validation")
    problems = validate_draft(fixture["draft"], hook)
    if problems:
        raise ValueError("Demo draft failed validation: " + "; ".join(problems))
    result = {
        "mode": "offline_synthetic_demo",
        "status": "needs_review",
        "live_model_called": False,
        "draft": fixture["draft"],
        "quote_check": quote_check,
        "problems": problems,
        "practice_only": True,
        "human_review_required": True,
    }
    output = ROOT / "outputs/demo_result.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("OFFLINE DEMO: synthetic evidence and a prewritten draft; no model call.")
    print("Quote check: matched")
    print("Basic draft checks: passed")
    print("Status: needs_review")
    print("Saved:", output)
    print("Nothing sent.")


if __name__ == "__main__":
    main()
