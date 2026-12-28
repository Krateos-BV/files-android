#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 XeniaCloud
# SPDX-License-Identifier: GPL-3.0-or-later
import os
import pathlib
import subprocess
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).with_name("sync_automerge.sh")
STUB = """#!/bin/sh
case "$*" in
  *branches/*) printf '%s\\n' $REQUIRED ;;
  *pulls?state*) echo 7 ;;
  "pr merge"*) echo "$*" >> "$CALLS" ;;
esac
"""


class AutomergeTest(unittest.TestCase):
    def merge_calls(self, required):
        with tempfile.TemporaryDirectory() as folder:
            stub = pathlib.Path(folder, "gh")
            stub.write_text(STUB)
            stub.chmod(0o755)
            calls = pathlib.Path(folder, "calls")
            calls.touch()
            env = dict(os.environ, PATH=f"{folder}:{os.environ['PATH']}", GITHUB_REPOSITORY="o/r",
                       REQUIRED=required, CALLS=str(calls))
            subprocess.run(["bash", str(SCRIPT), "main", "upstream-sync/main"], env=env, check=True,
                           capture_output=True)
            return calls.read_text().splitlines()

    def test_merges_automatically_when_both_gates_are_required(self):
        self.assertEqual(["pr merge 7 --repo o/r --auto --merge"],
                         self.merge_calls("conflict-markers qa-gate smoke-test"))

    def test_leaves_the_pr_alone_when_a_gate_is_missing(self):
        for required in ("", "conflict-markers", "qa-gate", "smoke-test"):
            self.assertEqual([], self.merge_calls(required), required)


if __name__ == "__main__":
    unittest.main()
