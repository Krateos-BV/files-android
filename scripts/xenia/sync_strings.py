#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 XeniaCloud
# SPDX-License-Identifier: GPL-3.0-or-later
import re
import xml.etree.ElementTree

ENTRY = re.compile(
    r'[ \t]*<(string|plurals|string-array)\b(?=[^>]*?\sname="([^"]+)")(?:[^>]*?/>|[^>]*?(?<!/)>.*?</\1>)[ \t]*\n?',
    re.S,
)
COMMENT = re.compile(r"<!--.*?-->", re.S)
CLOSING = "</resources>"


class Unmergeable(Exception):
    pass


def entries(text):
    visible = COMMENT.sub(lambda found: " " * len(found.group(0)), text)
    result = {}
    for found in ENTRY.finditer(visible):
        key = (found.group(1), found.group(2))
        if key in result:
            raise Unmergeable(f"{key[1]} is defined twice")
        result[key] = (found.start(), found.end(), text[found.start():found.end()])
    return result


def outside_entries(text):
    return "".join(ENTRY.sub("", COMMENT.sub("", text)).split())


def value(entry):
    return entry[2].strip() if entry else None


def merge_strings(base, ours, theirs, translation):
    if outside_entries(base) != outside_entries(theirs):
        raise Unmergeable("upstream changed something other than strings")
    old, mine, new = entries(base), entries(ours), entries(theirs)
    edits, added, kept = [], [], []
    for key in list(new) + [key for key in old if key not in new]:
        before, local, after = value(old.get(key)), value(mine.get(key)), value(new.get(key))
        if after == before or after == local:
            continue
        if local != before:
            if not translation:
                raise Unmergeable(f"{key[1]} changed on both sides")
            kept.append(key[1])
        elif key not in mine:
            added.append(new[key][2].rstrip("\n") + "\n")
        else:
            start, end, _ = mine[key]
            edits.append((start, end, new[key][2] if key in new else ""))
    merged = ours
    for start, end, replacement in sorted(edits, reverse=True):
        merged = merged[:start] + replacement + merged[end:]
    if added:
        head, closing, tail = merged.rpartition(CLOSING)
        if not closing:
            raise Unmergeable("no closing resources tag")
        merged = head + "".join(added) + closing + tail
    xml.etree.ElementTree.fromstring(merged.encode())
    return merged, kept
