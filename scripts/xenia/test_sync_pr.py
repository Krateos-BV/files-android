#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 XeniaCloud
# SPDX-License-Identifier: GPL-3.0-or-later
import unittest

from sync_pr import LISTED, payload

CLEAN = {"target": "a" * 40, "capped": None, "conflicts": [], "kept": {}, "workflows": []}


def build(report, commits=("abc1234 fix: something",)):
    return payload(report, list(commits), "nextcloud/app", "main", "upstream-sync/main", "main")


class PayloadTest(unittest.TestCase):
    def test_clean_merge_opens_a_ready_pull_request(self):
        result = build(CLEAN)
        self.assertFalse(result["draft"])
        self.assertIn("This merge was clean.", result["body"])
        self.assertEqual("Upstream sync: 1 new commit(s) from nextcloud/app", result["title"])

    def test_conflicts_open_a_draft_that_lists_the_files(self):
        result = build({**CLEAN, "conflicts": ["app/Old.java"]})
        self.assertTrue(result["draft"])
        self.assertIn("app/Old.java", result["body"])

    def test_capped_sync_names_the_commit_and_schema(self):
        result = build({**CLEAN, "capped": {"commit": "b" * 40, "schema": "TalkDatabase/27"}})
        self.assertIn("b" * 9, result["body"])
        self.assertIn("TalkDatabase/27", result["body"])

    def test_commit_list_is_capped(self):
        result = build(CLEAN, [f"{n} commit" for n in range(LISTED + 5)])
        self.assertIn("... and 5 more", result["body"])


if __name__ == "__main__":
    unittest.main()
