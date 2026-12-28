#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 XeniaCloud
# SPDX-License-Identifier: GPL-3.0-or-later
"""List what a reviewer must look at in a sync: permission and database schema changes."""
import re

COMMENT = re.compile(r"<!--.*?-->", re.DOTALL)
PERMISSION = re.compile(r"<uses-permission[\w-]*\s[^>]*?android:name\s*=\s*[\"']([^\"']+)[\"']")
MANIFESTS = ":(glob)**/AndroidManifest.xml"
SCHEMAS = "app/schemas"


def declared_permissions(repo, rev, path):
    manifest = (repo.blob(rev, path) or b"").decode(errors="replace")
    return set(PERMISSION.findall(COMMENT.sub("", manifest)))


def permission_changes(repo, older, newer):
    changes = []
    for path in repo.paths("diff", "--name-only", "--no-renames", "-z", older, newer, "--", MANIFESTS):
        before = declared_permissions(repo, older, path)
        after = declared_permissions(repo, newer, path)
        changes += [f"- {name} ({path})" for name in sorted(before - after)]
        changes += [f"+ {name} ({path})" for name in sorted(after - before)]
    return changes


def schema_changes(repo, older, newer):
    return repo.text("diff", "--name-status", "--no-renames", older, newer, "--", SCHEMAS).splitlines()


def review_changes(repo, older, newer):
    return [("Permission changes", permission_changes(repo, older, newer)),
            ("Database schema changes", schema_changes(repo, older, newer))]
