import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import review


class ReviewTests(unittest.TestCase):
    def test_review_belongs_to_this_revision(self):
        ok = dict(id=31, user=dict(id=review.COPILOT_ID, type="Bot"), submitted_at="now",
                  state="COMMENTED", commit_id="head", body="Copilot reviewed 2 out of 2 changed files.")
        self.assertEqual(review.reviewed([ok], "head"), 31)
        for change in [dict(commit_id="old"), dict(user=None), dict(state="DISMISSED"),
                       dict(user=dict(login="Copilot", id=10, type="Bot")),
                       dict(submitted_at=None), dict(state="PENDING")]:
            self.assertIsNone(review.reviewed([{**ok, **change}], "head"))

    def test_failed_review_does_not_count(self):
        base = dict(id=31, user=dict(id=review.COPILOT_ID, type="Bot"), submitted_at="now",
                    state="COMMENTED", commit_id="head")
        success = dict(base, id=32, body="Copilot reviewed 1 out of 2 changed files.")
        for body in [None, "", "Copilot encountered an error and was unable to review this pull request.",
                     "Copilot was unable to review this pull request because of a quota limit.",
                     "Copilot wasn’t able to review any files in this pull request.",
                     "Copilot reviewed 0 out of 5 changed files."]:
            failure = dict(base, body=body)
            self.assertIsNone(review.reviewed([failure], "head"))
            self.assertEqual(review.reviewed([failure, success], "head"), 32)

    def test_file_summary(self):
        item = dict(filename="</pre>\n# header", additions=1, deletions=0, status="added")
        result, count = review.preview([item], 1, "head")
        self.assertNotIn("\n# header", result)
        self.assertEqual(result.count("</pre>"), 1)
        self.assertIn("no patch", result)
        self.assertEqual(count, 0)
        with self.assertRaises(SystemExit):
            review.preview([item], 2, "head")
        item["patch"] = "@@ -1 +1 @@\n+<<<<<<< HEAD"
        self.assertEqual(review.preview([item], 1, "head")[1], 1)

    def test_pagination(self):
        with patch.object(review, "request", side_effect=[list(range(100)), [100]]):
            self.assertEqual(list(review.pages("files")), list(range(101)))

    def test_stale_job(self):
        with patch.object(review, "request", return_value={"head": {"sha": "next"}}):
            with self.assertRaises(SystemExit):
                review.current("pulls/1", "old")

    def test_timeout_fails_without_a_review(self):
        with tempfile.TemporaryDirectory() as directory:
            event = Path(directory) / "event.json"
            summary = Path(directory) / "summary"
            event.write_text(json.dumps(dict(number=1, pull_request=dict(head=dict(sha="head")))))
            env = dict(GITHUB_REPOSITORY="luma-lang/luma", GITHUB_EVENT_PATH=str(event),
                       GITHUB_STEP_SUMMARY=str(summary))
            with patch.dict(os.environ, env), patch.object(review, "current"), \
                    patch.object(review, "pages", return_value=[]), patch("time.sleep"):
                with self.assertRaises(SystemExit):
                    review.main("copilot")
                self.assertIn("No completed Copilot review", summary.read_text())


if __name__ == "__main__":
    unittest.main()
