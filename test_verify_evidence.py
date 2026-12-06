import unittest

from verify_evidence import check_quote


class QuoteCheckTests(unittest.TestCase):
    def setUp(self):
        self.url = "https://example.com/fictional-test-source"
        self.evidence = [{"source_url": self.url, "text": "Add duplicate-event tests"}]

    def test_matching_quote_still_needs_review(self):
        self.assertEqual(check_quote(self.evidence, "duplicate-event tests", self.url)["status"], "needs_review")

    def test_invented_quote_is_rejected(self):
        self.assertEqual(check_quote(self.evidence, "Identifies real companies", self.url)["reason"], "quote_not_in_source")

    def test_wrong_source_is_rejected(self):
        self.assertEqual(check_quote(self.evidence, "duplicate-event tests", "https://example.com/other")["reason"], "unknown_source_url")

    def test_empty_quote_is_rejected(self):
        self.assertEqual(check_quote(self.evidence, "", self.url)["reason"], "empty_quote")

    def test_known_generic_message_is_skipped(self):
        evidence = [{"source_url": self.url, "text": "Initial commit for GTM Stage 2"}]
        self.assertEqual(check_quote(evidence, evidence[0]["text"], self.url)["status"], "skipped")

    def test_quote_must_match_the_cited_source(self):
        evidence = self.evidence + [{"source_url": "https://example.com/other", "text": "Fix retries"}]
        self.assertEqual(check_quote(evidence, "Fix retries", self.url)["status"], "rejected")


if __name__ == "__main__":
    unittest.main()
