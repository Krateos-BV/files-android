#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 XeniaCloud
# SPDX-License-Identifier: GPL-3.0-or-later
# Let GitHub merge a clean sync PR by itself, but only once the base branch requires every
# check named after the two branches.
set -euo pipefail

base=$1
head=$2
gates=("${@:3}")

if [ "${#gates[@]}" -eq 0 ]; then
  echo "::error title=Auto-merge::No required checks were named."
  exit 1
fi

required=$(gh api "repos/$GITHUB_REPOSITORY/branches/$base" --jq '.protection.required_status_checks.contexts[]?')
for gate in "${gates[@]}"; do
  if ! grep -qxF "$gate" <<< "$required"; then
    echo "::notice title=Auto-merge off::$gate is not a required check on $base, so the sync PR waits for a person."
    exit 0
  fi
done

owner=${GITHUB_REPOSITORY%/*}
number=$(gh api "repos/$GITHUB_REPOSITORY/pulls?state=open&head=$owner:$head&base=$base" --jq '.[0].number')
gh pr merge "$number" --repo "$GITHUB_REPOSITORY" --auto --merge
