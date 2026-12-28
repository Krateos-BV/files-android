#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 XeniaCloud
# SPDX-License-Identifier: GPL-3.0-or-later
"""Merge upstream into HEAD without bringing back the brand, fork versions or workflows.

The merge stops before the first upstream commit that adds a database schema no
upstream release has. The result is written to --branch as a merge commit.

Exit code: 0 clean, 2 conflicts left in the commit, 3 nothing to merge.
"""
import argparse
import json
import pathlib
import sys
import xml.etree.ElementTree

from sync_git import Repo
from sync_prepare import is_resource, prepared
from sync_strings import Unmergeable, merge_strings
from sync_target import sync_target

CLEAN, CONFLICTS, NOTHING = 0, 2, 3
WORKFLOWS = ".github/workflows"


def three_way(repo, base, ours, theirs):
    output = repo.run("merge-tree", "--write-tree", "-z", "--name-only", "--no-messages",
                      f"--merge-base={base}", ours, theirs, ok=(0, 1))
    tree, *conflicts = [part for part in output.decode().split("\0") if part]
    return tree, conflicts


def changed(repo, older, newer, *scope):
    return repo.paths("diff", "-z", "--name-only", "--no-renames", older, newer, "--", *scope)


def string_resolutions(repo, base, ours, theirs):
    resolved, kept = {}, {}
    both = set(changed(repo, base, ours)) & set(changed(repo, base, theirs))
    for path in sorted(filter(is_resource, both)):
        versions = [repo.blob(rev, path) for rev in (base, ours, theirs)]
        if None in versions:
            continue
        translation = pathlib.PurePosixPath(path).parent.name.startswith("values-")
        try:
            merged, ours_won = merge_strings(*(v.decode() for v in versions), translation)
        except (Unmergeable, UnicodeDecodeError, xml.etree.ElementTree.ParseError):
            continue
        resolved[path] = merged.encode()
        if ours_won:
            kept[path] = ours_won
    return resolved, kept


def merge(repo, upstream, release_prefix, branch, title):
    ours = repo.text("rev-parse", "HEAD")
    target, capped = sync_target(repo, ours, upstream, release_prefix)
    report = {"target": target, "capped": capped, "conflicts": [], "kept": {}, "workflows": []}
    if repo.is_ancestor(target, ours):
        return NOTHING, report
    base = repo.text("merge-base", ours, target)
    old, new = prepared(repo, base, target)
    tree, conflicts = three_way(repo, old, ours, new)
    changes, report["kept"] = string_resolutions(repo, old, ours, new)
    for path in changed(repo, ours, tree, WORKFLOWS):
        changes[path] = repo.blob(ours, path)
    report["workflows"] = changed(repo, base, target, WORKFLOWS)
    report["conflicts"] = [p for p in conflicts if p not in changes]
    final = repo.rewrite_tree(tree, changes)
    commit = repo.text("commit-tree", final, "-p", ours, "-p", target, "-m", f"{title} up to {target[:9]}")
    repo.run("update-ref", f"refs/heads/{branch}", commit)
    return (CONFLICTS if report["conflicts"] else CLEAN), report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--repo", default=".")
    parser.add_argument("--upstream", required=True, help="upstream ref to merge")
    parser.add_argument("--releases", default="refs/tags/upstream-release", help="ref prefix of upstream release tags")
    parser.add_argument("--branch", help="branch to write the merge commit to")
    parser.add_argument("--ours", default="HEAD", help="fork ref the target is chosen for")
    parser.add_argument("--target-only", action="store_true", help="print the commit to merge and stop")
    parser.add_argument("--title", default="chore(sync): merge upstream")
    parser.add_argument("--report", help="write a JSON report to this file")
    args = parser.parse_args(argv)
    repo = Repo(args.repo)
    if args.target_only:
        ours = repo.text("rev-parse", args.ours)
        print(sync_target(repo, ours, args.upstream, args.releases)[0])
        return CLEAN
    if not args.branch:
        parser.error("--branch is required")
    code, report = merge(repo, args.upstream, args.releases, args.branch, args.title)
    text = json.dumps(report, indent=2)
    if args.report:
        pathlib.Path(args.report).write_text(text + "\n", encoding="utf-8")
    print(text)
    return code


if __name__ == "__main__":
    sys.exit(main())
