import json
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import demo


class DemoTests(unittest.TestCase):
    def test_offline_demo_works_from_fresh_directory(self):
        fixture = (Path(__file__).parent / "fixtures/demo.json").read_text(encoding="utf-8")
        with TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "fixtures").mkdir()
            (root / "fixtures/demo.json").write_text(fixture, encoding="utf-8")
            with patch.object(demo, "ROOT", root), patch("urllib.request.urlopen", side_effect=AssertionError("Network forbidden")):
                demo.main()
            result = json.loads((root / "outputs/demo_result.json").read_text(encoding="utf-8"))
            self.assertFalse(result["live_model_called"])
            self.assertTrue(result["human_review_required"])
            self.assertEqual(result["status"], "needs_review")


if __name__ == "__main__":
    unittest.main()
