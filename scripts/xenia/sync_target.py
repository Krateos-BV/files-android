#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 XeniaCloud
# SPDX-License-Identifier: GPL-3.0-or-later
import re

RELEASE = re.compile(r"^(stable-|v)?\d+\.\d+\.\d+$")
SCHEMA = re.compile(r"^(app/schemas/[^/]+)/(\d+)\.json$")


def released_versions(repo, release_prefix):
    refs = repo.text("for-each-ref", "--format=%(refname)", release_prefix).split()
    releases = [ref for ref in refs if RELEASE.match(ref[len(release_prefix):].lstrip("/"))]
    if not releases:
        raise RuntimeError(f"no upstream release tags under {release_prefix}")
    newest = {}
    for ref in releases:
        for path in repo.paths("ls-tree", "-r", "-z", "--name-only", ref, "--", "app/schemas"):
            found = SCHEMA.match(path)
            if found:
                database, version = found.group(1), int(found.group(2))
                newest[database] = max(version, newest.get(database, 0))
    return newest


def unreleased_schema(repo, commit, released):
    added = repo.paths("diff", "-z", "--name-only", "--no-renames", "--diff-filter=A",
                       f"{commit}^1", commit, "--", "app/schemas")
    for path in added:
        found = SCHEMA.match(path)
        if found and int(found.group(2)) > released.get(found.group(1), 0):
            return path
    return None


def sync_target(repo, ours, upstream, release_prefix):
    released = released_versions(repo, release_prefix)
    pending = repo.text("rev-list", "--first-parent", "--reverse", f"{ours}..{upstream}").split()
    for commit in pending:
        schema = unreleased_schema(repo, commit, released)
        if schema:
            return repo.text("rev-parse", f"{commit}^1"), {"commit": commit, "schema": schema}
    return repo.text("rev-parse", upstream), None
