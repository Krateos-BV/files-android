#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 XeniaCloud
# SPDX-License-Identifier: GPL-3.0-or-later
import pathlib
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).parent))

from sync_git import Repo
from sync_merge import CLEAN, CONFLICTS, NOTHING, merge

STRINGS = "app/src/main/res/values/strings.xml"
DUTCH = "app/src/main/res/values-nl/strings.xml"
BUILD = "app/build.gradle.kts"
WORKFLOW = ".github/workflows/check.yml"
CODE = "app/src/main/java/Main.kt"
RELEASES = "refs/tags/upstream-release"
DATABASE = "app/src/main/java/TalkDatabase.kt"
CONSTANT = "app/src/main/java/ProviderMeta.java"


def resources(**strings):
    body = "".join(f'    <string name="{name}">{text}</string>\n' for name, text in strings.items())
    return f"<resources>\n{body}</resources>\n"


def build(code, sdk):
    return f"versionCode = {code}\n\n\n\n\ncompileSdk = {sdk}\n"


class SyncMergeTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = pathlib.Path(folder.name)
        self.git("init", "-q", "-b", "main")
        self.git("config", "user.name", "test")
        self.git("config", "user.email", "test@example.invalid")
        self.commit({
            STRINGS: resources(title="Nextcloud", hello="Hello"),
            DUTCH: resources(title="Nextcloud", hello="Hallo"),
            BUILD: build(100, 35),
            WORKFLOW: "name: upstream\n",
            CODE: "val a = 1\n",
            "app/schemas/db/1.json": "{}\n",
            DATABASE: "@Database(\n    version = 1,\n)\n",
            CONSTANT: "int DB_VERSION = 1;\n",
        })
        self.git("tag", "upstream-release/1.0.0")
        self.git("branch", "upstream")

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), *args], check=True, capture_output=True, text=True).stdout

    def commit(self, files):
        for name, content in files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "change")
        return self.git("rev-parse", "HEAD").strip()

    def on(self, branch, files):
        self.git("checkout", "-q", branch)
        commit = self.commit(files)
        self.git("checkout", "-q", "main")
        return commit

    def sync(self):
        return merge(Repo(self.root), "refs/heads/upstream", RELEASES, "sync", "sync")

    def merged(self, path):
        return self.git("show", f"sync:{path}")

    def fork(self):
        self.on("main", {
            STRINGS: resources(title="XeniaCloud", hello="Hello"),
            DUTCH: resources(title="XeniaCloud", hello="Hoi"),
            BUILD: build(261, 35),
            WORKFLOW: "name: fork\n",
        })

    def test_keeps_brand_version_and_workflows(self):
        self.fork()
        self.on("upstream", {
            STRINGS: resources(title="Nextcloud", hello="Hello", more="Open Nextcloud"),
            DUTCH: resources(title="Nextcloud", hello="Goedendag", more="Nextcloud openen"),
            BUILD: build(101, 36),
            WORKFLOW: "name: upstream v2\n",
        })
        code, report = self.sync()
        self.assertEqual(CLEAN, code)
        self.assertIn('name="more">Open XeniaCloud<', self.merged(STRINGS))
        self.assertIn('name="more">XeniaCloud openen<', self.merged(DUTCH))
        self.assertIn('name="hello">Hoi<', self.merged(DUTCH))
        self.assertNotIn("Nextcloud", self.merged(STRINGS) + self.merged(DUTCH))
        self.assertEqual(build(261, 36), self.merged(BUILD))
        self.assertEqual("name: fork\n", self.merged(WORKFLOW))
        self.assertEqual({DUTCH: ["hello"]}, report["kept"])
        self.assertEqual([WORKFLOW], report["workflows"])
        self.assertEqual(2, len(self.git("log", "-1", "--format=%P", "sync").split()))

    def test_leaves_code_conflicts_for_review(self):
        self.on("main", {CODE: "val a = 2\n"})
        self.on("upstream", {CODE: "val a = 3\n"})
        code, report = self.sync()
        self.assertEqual(CONFLICTS, code)
        self.assertEqual([CODE], report["conflicts"])

    def test_english_string_changed_on_both_sides_is_a_conflict(self):
        self.on("main", {STRINGS: resources(title="XeniaCloud", hello="Hi")})
        self.on("upstream", {STRINGS: resources(title="Nextcloud", hello="Howdy")})
        code, report = self.sync()
        self.assertEqual(CONFLICTS, code)
        self.assertEqual([STRINGS], report["conflicts"])

    def test_stops_before_an_unreleased_schema(self):
        safe = self.on("upstream", {CODE: "val a = 3\n"})
        unsafe = self.on("upstream", {"app/schemas/db/2.json": "{}\n"})
        code, report = self.sync()
        self.assertEqual(CLEAN, code)
        self.assertEqual(safe, report["target"])
        self.assertEqual(unsafe, report["capped"]["commit"])

    def test_stops_before_a_version_bump_without_schema_file(self):
        for path, content in ((DATABASE, "@Database(version = 2)\n"), (CONSTANT, "int DB_VERSION = 2;\n")):
            with self.subTest(path=path):
                self.git("branch", "-f", "upstream", "main")
                safe = self.on("upstream", {CODE: f"// {path}\n"})
                unsafe = self.on("upstream", {path: content})
                report = self.sync()[1]
                self.assertEqual(safe, report["target"])
                self.assertEqual(unsafe, report["capped"]["commit"])

    def test_a_version_the_fork_already_has_does_not_stop(self):
        self.on("main", {DATABASE: "@Database(version = 2)\n"})
        self.on("upstream", {DATABASE: "@Database(version = 2) // same\n", CODE: "val a = 3\n"})
        self.assertIsNone(self.sync()[1]["capped"])

    def test_takes_a_schema_once_a_release_has_it(self):
        unsafe = self.on("upstream", {"app/schemas/db/2.json": "{}\n"})
        self.git("tag", "upstream-release/2.0.0", unsafe)
        code, report = self.sync()
        self.assertEqual(CLEAN, code)
        self.assertIsNone(report["capped"])

    def test_nothing_to_merge(self):
        self.on("upstream", {"app/schemas/db/2.json": "{}\n"})
        self.assertEqual(NOTHING, self.sync()[0])


if __name__ == "__main__":
    unittest.main()
