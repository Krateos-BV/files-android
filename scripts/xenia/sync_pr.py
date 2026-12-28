#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 XeniaCloud
# SPDX-License-Identifier: GPL-3.0-or-later
"""Print the JSON payload of the sync pull request described by a sync_merge report."""
import argparse
import json
import pathlib
import sys

from sync_git import Repo
from sync_review import review_changes

LISTED = 300
FENCE = "````"


def fenced(lines):
    shown = lines[:LISTED]
    if len(lines) > LISTED:
        shown.append(f"... and {len(lines) - LISTED} more")
    return "\n".join([f"{FENCE}text", *shown, FENCE])


def section(heading, lines):
    return [f"## {heading}", fenced(lines)] if lines else []


def payload(report, commits, upstream_repo, upstream_branch, head, base, review=()):
    conflicts = report["conflicts"]
    status = "This merge was clean."
    if conflicts:
        status = ("**This merge has unresolved conflicts**, so the PR is a draft. Resolve every file listed below "
                  "before marking it ready: a modify/delete conflict leaves no conflict markers.")
    parts = [f"Automated sync with [{upstream_repo}](https://github.com/{upstream_repo}) {upstream_branch}, "
             f"up to {report['target'][:9]}.", status]
    if report["capped"]:
        parts.append(f"The sync stops before {report['capped']['commit'][:9]}, which brings an unreleased database "
                     f"schema (`{report['capped']['schema']}`). It follows once an upstream release has it.")
    parts.append("Merge with **Create a merge commit**, never squash or rebase: either drops the upstream "
                 "ancestry and the same commits come back in the next sync.")
    parts += section("Conflicts", conflicts)
    for heading, lines in review:
        parts += section(heading, lines)
    parts += section("Strings kept from the fork",
                     [f"{path}: {', '.join(keys)}" for path, keys in report["kept"].items()])
    parts += section("Upstream workflow changes not taken", report["workflows"])
    parts += section("Upstream commits", commits)
    return {"title": f"Upstream sync: {len(commits)} new commit(s) from {upstream_repo}",
            "head": head, "base": base, "body": "\n\n".join(parts), "draft": bool(conflicts)}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", required=True)
    parser.add_argument("--upstream-repo", required=True)
    parser.add_argument("--upstream-branch", required=True)
    parser.add_argument("--head", required=True)
    parser.add_argument("--base", required=True)
    args = parser.parse_args(argv)
    report = json.loads(pathlib.Path(args.report).read_text(encoding="utf-8"))
    repo = Repo(".")
    commits = repo.text("log", "--format=%h %s", f"HEAD..{report['target']}").splitlines()
    print(json.dumps(payload(report, commits, args.upstream_repo, args.upstream_branch, args.head, args.base,
                             review_changes(repo, "HEAD", args.head))))


if __name__ == "__main__":
    sys.exit(main())
