#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 XeniaCloud
# SPDX-License-Identifier: GPL-3.0-or-later
import pathlib
import subprocess
import tempfile
import unittest

from sync_git import Repo
from sync_review import review_changes

MANIFEST = "app/src/main/AndroidManifest.xml"


def permission(name):
    return f'    <uses-permission android:name="android.permission.{name}" />\n'


class ReviewTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.root = pathlib.Path(self.dir.name)
        self.git("init", "-q")

    def git(self, *args):
        identity = ("-c", "user.name=t", "-c", "user.email=t@example.invalid")
        subprocess.run(["git", "-C", self.dir.name, *identity, *args], check=True)

    def commit(self, files):
        for name, text in files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        self.git("add", "-A")
        self.git("commit", "-qm", "c")

    def test_lists_permission_and_schema_changes(self):
        self.commit({MANIFEST: permission("CAMERA")})
        self.commit({MANIFEST: permission("RECORD_AUDIO"), "app/schemas/Db/2.json": "{}"})
        permissions, schemas = review_changes(Repo(self.dir.name), "HEAD~1", "HEAD")
        self.assertEqual([f"- android.permission.CAMERA ({MANIFEST})",
                          f"+ android.permission.RECORD_AUDIO ({MANIFEST})"], permissions[1])
        self.assertEqual(["A\tapp/schemas/Db/2.json"], schemas[1])

    def test_lists_multi_line_declarations(self):
        self.commit({MANIFEST: "<manifest />"})
        self.commit({MANIFEST: '''<uses-permission
            android:name="android.permission.BLUETOOTH"
            android:maxSdkVersion="30" />
        <!-- <uses-permission android:name="android.permission.CAMERA" /> -->'''})
        permissions, _ = review_changes(Repo(self.dir.name), "HEAD~1", "HEAD")
        self.assertEqual([f"+ android.permission.BLUETOOTH ({MANIFEST})"], permissions[1])

    def test_reformatted_declaration_is_not_a_change(self):
        self.commit({MANIFEST: permission("CAMERA")})
        self.commit({MANIFEST: '<uses-permission\n    android:name="android.permission.CAMERA" />'})
        permissions, _ = review_changes(Repo(self.dir.name), "HEAD~1", "HEAD")
        self.assertEqual([], permissions[1])

    def test_unrelated_change_lists_nothing(self):
        self.commit({"a.txt": "1"})
        self.commit({"a.txt": "2"})
        self.assertEqual([[], []], [lines for _, lines in review_changes(Repo(self.dir.name), "HEAD~1", "HEAD")])


if __name__ == "__main__":
    unittest.main()
