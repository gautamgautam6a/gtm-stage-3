"""Offline tests: no GitHub access and no AI credits needed."""

import io
import json
import unittest
from unittest.mock import patch

from signals import REPOSITORY, recent_commits


class CommitCollectionTests(unittest.TestCase):
    def collect(self, payload):
        with patch("signals.urlopen", return_value=io.BytesIO(json.dumps(payload).encode())):
            return recent_commits()

    def test_preserves_message_and_source(self):
        sha = "a" * 40
        url = f"https://github.com/{REPOSITORY}/commit/{sha}"
        result = self.collect([{
            "sha": sha, "html_url": url,
            "commit": {"message": "Add duplicate-event tests\n\nTest replay behavior.",
                       "committer": {"date": "2026-12-01T12:00:00Z"}},
        }])
        self.assertEqual(result["evidence"][0]["source_url"], url)
        self.assertEqual(result["evidence"][0]["text"], "Add duplicate-event tests\n\nTest replay behavior.")

    def test_empty_response_is_not_an_invented_signal(self):
        result = self.collect([])
        self.assertEqual(result["status"], "no_recent_evidence")
        self.assertEqual(result["evidence"], [])

    def test_rejects_wrong_source(self):
        with self.assertRaises(ValueError):
            self.collect([{"sha": "a" * 40, "html_url": "https://example.com/wrong"}])


if __name__ == "__main__":
    unittest.main()
