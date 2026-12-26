#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 XeniaCloud
# SPDX-License-Identifier: GPL-3.0-or-later
import pathlib
import re
import tempfile

import brand_strings

RESOURCE = re.compile(r"^app/src/([^/]+)/res/values[^/]*/[^/]+\.xml$")
BUILD_FILES = ("app/build.gradle", "app/build.gradle.kts")
VERSION_LINE = re.compile(rb"^[ \t]*version(?:Code|Name)\b.*$", re.M)


def is_resource(path):
    found = RESOURCE.match(path)
    return bool(found) and found.group(1) not in brand_strings.SKIPPED_SOURCE_SETS


def rebranded(path, content, allowlist, inherited):
    with tempfile.TemporaryDirectory() as folder:
        file = pathlib.Path(folder, pathlib.Path(path).parent.name, pathlib.Path(path).name)
        file.parent.mkdir()
        file.write_bytes(content)
        brand_strings.apply(file, allowlist, inherited)
        return file.read_bytes()


def with_versions_of(base, theirs):
    wanted = VERSION_LINE.findall(base)
    if len(wanted) != len(VERSION_LINE.findall(theirs)):
        return theirs
    replacements = iter(wanted)
    return VERSION_LINE.sub(lambda _: next(replacements), theirs)


def prepared(repo, base, theirs):
    allowlist = brand_strings.names_in(brand_strings.ALLOWLIST)
    inherited = brand_strings.names_in(brand_strings.INHERIT)
    changed = repo.paths("diff", "-z", "--name-only", "--no-renames", base, theirs)
    old, new = {}, {}
    for path in changed:
        before, after = repo.blob(base, path), repo.blob(theirs, path)
        if is_resource(path):
            if before is not None:
                old[path] = rebranded(path, before, allowlist, inherited)
            if after is not None:
                new[path] = rebranded(path, after, allowlist, inherited)
        elif path in BUILD_FILES and before is not None and after is not None:
            new[path] = with_versions_of(before, after)
    old_tree = repo.rewrite_tree(base, old)
    new_tree = repo.rewrite_tree(theirs, new)
    old_commit = repo.text("commit-tree", old_tree, "-m", "sync base")
    return old_commit, repo.text("commit-tree", new_tree, "-p", old_commit, "-m", "sync theirs")
