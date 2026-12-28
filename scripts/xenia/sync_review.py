#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 XeniaCloud
# SPDX-License-Identifier: GPL-3.0-or-later
"""List what a reviewer must look at in a sync: permission and database schema changes."""
import re

PERMISSION = re.compile(r"^([+-])\s*<uses-permission[^>]*?android:name=\"([^\"]+)\"")
MANIFESTS = ":(glob)**/AndroidManifest.xml"
SCHEMAS = "app/schemas"


def permission_changes(repo, older, newer):
    changes = []
    path = ""
    for line in repo.text("diff", "-U0", "--no-renames", older, newer, "--", MANIFESTS).splitlines():
        if line.startswith("diff --git "):
            path = line.split(" b/")[-1]
        match = PERMISSION.match(line)
        if match:
            changes.append(f"{match.group(1)} {match.group(2)} ({path})")
    return changes


def schema_changes(repo, older, newer):
    return repo.text("diff", "--name-status", "--no-renames", older, newer, "--", SCHEMAS).splitlines()


def review_changes(repo, older, newer):
    return [("Permission changes", permission_changes(repo, older, newer)),
            ("Database schema changes", schema_changes(repo, older, newer))]
