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
  *branches/*) printf '%s\\n' "$REQUIRED" ;;
  *pulls?state*) echo 7 ;;
  "pr merge"*) echo "$*" >> "$CALLS" ;;
esac
"""


GATES = ("qa-gate", "smoke-test", "Build (unsigned)", "Unit tests")


class AutomergeTest(unittest.TestCase):
    def merge_calls(self, required, gates=GATES):
        with tempfile.TemporaryDirectory() as folder:
            stub = pathlib.Path(folder, "gh")
            stub.write_text(STUB)
            stub.chmod(0o755)
            calls = pathlib.Path(folder, "calls")
            calls.touch()
            env = dict(os.environ, PATH=f"{folder}:{os.environ['PATH']}", GITHUB_REPOSITORY="o/r",
                       REQUIRED="\n".join(required), CALLS=str(calls))
            subprocess.run(["bash", str(SCRIPT), "main", "upstream-sync/main", *gates], env=env, check=True,
                           capture_output=True)
            return calls.read_text().splitlines()

    def test_merges_automatically_when_every_named_check_is_required(self):
        self.assertEqual(["pr merge 7 --repo o/r --auto --merge"], self.merge_calls(("conflict-markers", *GATES)))

    def test_leaves_the_pr_alone_when_any_named_check_is_missing(self):
        self.assertEqual([], self.merge_calls(()))
        for missing in GATES:
            self.assertEqual([], self.merge_calls([gate for gate in GATES if gate != missing]), missing)

    def test_refuses_to_run_without_named_checks(self):
        with self.assertRaises(subprocess.CalledProcessError):
            self.merge_calls(GATES, gates=())

if __name__ == "__main__":
    unittest.main()
