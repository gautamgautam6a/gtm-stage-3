import unittest

from review import make_review


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.hook = {"quote": "A documented feature", "source_url": "https://example.com/source"}
        self.draft = {**self.hook, "subject": "Checklist idea", "body": "Would this help? Best, Fictional Sender"}
        self.original = {"draft": self.draft.copy(), "github_blob_sha": "test"}

    def test_records_edits_and_keeps_original(self):
        edited = {**self.draft, "body": "Would this help? Best, Practice Sender"}
        result = make_review(self.original, edited, self.hook, "edit", "Fixed sender")
        self.assertEqual(result["original_draft"], self.draft)
        self.assertEqual(result["reviewed_draft"], edited)
        self.assertFalse(result["sending_supported"])

    def test_invalid_edit_cannot_be_accepted(self):
        with self.assertRaises(ValueError):
            make_review(self.original, {**self.draft, "quote": "Invented"}, self.hook, "edit", "Changed quote")

    def test_unchanged_edit_rejected(self):
        with self.assertRaises(ValueError):
            make_review(self.original, self.draft.copy(), self.hook, "edit", "No changes")

    def test_requires_note(self):
        with self.assertRaises(ValueError):
            make_review(self.original, None, self.hook, "approve", "")

    def test_can_record_rejection(self):
        result = make_review(self.original, None, self.hook, "reject", "Offer not relevant")
        self.assertEqual(result["status"], "rejected")


if __name__ == "__main__":
    unittest.main()
