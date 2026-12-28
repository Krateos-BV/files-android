#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 XeniaCloud
# SPDX-License-Identifier: GPL-3.0-or-later
import pathlib
import re

RELEASE = re.compile(r"^(stable-|v)?\d+\.\d+\.\d+$")
SCHEMA = re.compile(r"^(app/schemas/[^/]+)/(\d+)\.json$")
DECLARATION = r"(DB_VERSION|version)[[:space:]]*=[[:space:]]*[0-9]+"
DECLARED = re.compile(r"(?:DB_VERSION|version)\s*=\s*(\d+)")
DATABASE_SOURCES = [f":(glob)app/src/main/**/*{name}.{suffix}"
                    for name in ("Database", "ProviderMeta") for suffix in ("java", "kt")]


def release_refs(repo, release_prefix):
    refs = repo.text("for-each-ref", "--format=%(refname)", release_prefix).split()
    releases = [ref for ref in refs if RELEASE.match(ref[len(release_prefix):].lstrip("/"))]
    if not releases:
        raise RuntimeError(f"no upstream release tags under {release_prefix}")
    return releases


def schema_versions(repo, releases):
    newest = {}
    for ref in releases:
        for path in repo.paths("ls-tree", "-r", "-z", "--name-only", ref, "--", "app/schemas"):
            found = SCHEMA.match(path)
            if found:
                database, version = found.group(1), int(found.group(2))
                newest[database] = max(version, newest.get(database, 0))
    return newest


def declared_versions(repo, revs):
    found = repo.run("grep", "-E", DECLARATION, *revs, "--", *DATABASE_SOURCES, ok=(0, 1)).decode()
    newest = {}
    for line in found.splitlines():
        _, path, text = line.split(":", 2)
        database = pathlib.PurePosixPath(path).stem
        for version in DECLARED.findall(text):
            newest[database] = max(int(version), newest.get(database, 0))
    return newest


def unreleased_schema(repo, commit, released):
    added = repo.paths("diff", "-z", "--name-only", "--no-renames", "--diff-filter=A",
                       f"{commit}^1", commit, "--", "app/schemas")
    for path in added:
        found = SCHEMA.match(path)
        if found and int(found.group(2)) > released.get(found.group(1), 0):
            return path
    return None


def unreleased_declaration(repo, commit, allowed):
    for database, version in declared_versions(repo, [commit]).items():
        if version > allowed.get(database, 0):
            return f"{database} version {version}"
    return None


def sync_target(repo, ours, upstream, release_prefix):
    releases = release_refs(repo, release_prefix)
    released = schema_versions(repo, releases)
    allowed = declared_versions(repo, [*releases, ours])
    span = f"{ours}..{upstream}"
    pending = repo.text("rev-list", "--first-parent", "--reverse", span).split()
    declaring = set(repo.text("rev-list", "--first-parent", span, "--", *DATABASE_SOURCES).split())
    for commit in pending:
        schema = unreleased_schema(repo, commit, released)
        if not schema and commit in declaring:
            schema = unreleased_declaration(repo, commit, allowed)
        if schema:
            return repo.text("rev-parse", f"{commit}^1"), {"commit": commit, "schema": schema}
    return repo.text("rev-parse", upstream), None
