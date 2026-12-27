#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 XeniaCloud
# SPDX-License-Identifier: GPL-3.0-or-later
import os
import subprocess
import tempfile


class Repo:
    def __init__(self, path):
        self.path = str(path)
        self.listings = {}

    def run(self, *args, data=None, index=None, ok=(0,)):
        env = dict(os.environ, GIT_INDEX_FILE=index) if index else None
        done = subprocess.run(["git", "-C", self.path, *args], input=data, env=env, capture_output=True)
        if done.returncode not in ok:
            raise RuntimeError(f"git {' '.join(args)}: {done.stderr.decode(errors='replace').strip()}")
        return done.stdout

    def text(self, *args, **kwargs):
        return self.run(*args, **kwargs).decode().strip()

    def paths(self, *args):
        return [path for path in self.run(*args).decode().split("\0") if path]

    def listing(self, rev):
        if rev not in self.listings:
            records = self.paths("ls-tree", "-r", "-z", "--full-tree", rev)
            self.listings[rev] = {
                path: (meta.split()[0], meta.split()[2])
                for meta, path in (record.split("\t", 1) for record in records)
            }
        return self.listings[rev]

    def blob(self, rev, path):
        entry = self.listing(rev).get(path)
        return self.run("cat-file", "blob", entry[1]) if entry else None

    def is_ancestor(self, older, newer):
        done = subprocess.run(["git", "-C", self.path, "merge-base", "--is-ancestor", older, newer])
        return done.returncode == 0

    def rewrite_tree(self, rev, changes):
        with tempfile.TemporaryDirectory() as folder:
            index = os.path.join(folder, "index")
            self.run("read-tree", rev, index=index)
            records = []
            for path, content in changes.items():
                if content is None:
                    records.append(f"0 {'0' * 40}\t{path}")
                    continue
                blob = self.text("hash-object", "-w", "--stdin", data=content)
                mode = self.listing(rev).get(path, ("100644",))[0]
                records.append(f"{mode} {blob}\t{path}")
            if records:
                self.run("update-index", "-z", "--index-info", index=index,
                         data="".join(f"{record}\0" for record in records).encode())
            return self.text("write-tree", index=index)
