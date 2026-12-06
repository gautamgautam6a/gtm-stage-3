import io
import json
import unittest
from unittest.mock import patch

from writer import request_draft, validate_draft


class DraftTests(unittest.TestCase):
    def setUp(self):
        self.hook = {"quote": "A documented feature.", "source_url": "https://example.com/test",
                     "proposed_observation": "A documented feature.", "practice_offer": "A checklist idea",
                     "offer_status": "idea_only_checklist_not_created"}
        self.draft = {"subject": "Checklist idea", "body": "Would a checklist be useful?",
                      "quote": self.hook["quote"], "source_url": self.hook["source_url"]}

    def test_valid_shape_and_checks(self):
        self.assertEqual(validate_draft(self.draft, self.hook), [])

    def test_changed_quote_and_source_flagged(self):
        draft = {**self.draft, "quote": "Invented", "source_url": "https://example.com/wrong"}
        self.assertEqual(len(validate_draft(draft, self.hook)), 2)

    def test_overlong_body_flagged(self):
        draft = {**self.draft, "body": "word " * 89 + "question?"}
        self.assertIn("body must be under 90 words", validate_draft(draft, self.hook))

    def test_missing_field_rejected(self):
        with self.assertRaises(ValueError):
            validate_draft({"body": "Hello"}, self.hook)

    def test_mocked_api_sends_key_in_header_not_url(self):
        response = {"status": "completed", "steps": [{"type": "model_output", "content": [
            {"type": "text", "text": json.dumps(self.draft)}]}]}
        with patch("writer.urlopen", return_value=io.BytesIO(json.dumps(response).encode())) as mocked:
            self.assertEqual(request_draft(self.hook, "FAKE_TEST_KEY"), self.draft)
        request = mocked.call_args.args[0]
        self.assertNotIn("FAKE_TEST_KEY", request.full_url)
        self.assertEqual(request.get_header("X-goog-api-key"), "FAKE_TEST_KEY")
        self.assertFalse(json.loads(request.data)["store"])

    def test_incomplete_model_response_rejected(self):
        with patch("writer.urlopen", return_value=io.BytesIO(b'{"status":"failed"}')):
            with self.assertRaises(ValueError):
                request_draft(self.hook, "FAKE_TEST_KEY")


if __name__ == "__main__":
    unittest.main()
