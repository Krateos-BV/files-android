#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 XeniaCloud
# SPDX-License-Identifier: GPL-3.0-or-later
# Let GitHub merge a clean sync PR by itself, but only once the base branch requires the sync's gates.
set -euo pipefail

base=$1
head=$2

required=$(gh api "repos/$GITHUB_REPOSITORY/branches/$base" --jq '.protection.required_status_checks.contexts[]?')
for gate in qa-gate smoke-test; do
  if ! grep -qx "$gate" <<< "$required"; then
    echo "::notice title=Auto-merge off::$gate is not a required check on $base, so the sync PR waits for a person."
    exit 0
  fi
done

owner=${GITHUB_REPOSITORY%/*}
number=$(gh api "repos/$GITHUB_REPOSITORY/pulls?state=open&head=$owner:$head&base=$base" --jq '.[0].number')
gh pr merge "$number" --repo "$GITHUB_REPOSITORY" --auto --merge
