#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 XeniaCloud
# SPDX-License-Identifier: GPL-3.0-or-later
# Install an APK on the running emulator, launch it and fail if it crashes, hangs or exits.
set -euo pipefail

package=$1
apk=$2
settle_seconds=30

adb install -r "$apk"
adb logcat -b all -c
adb shell monkey -p "$package" -c android.intent.category.LAUNCHER 1
sleep "$settle_seconds"
adb logcat -b all -d > logcat.txt

crash_screen="cmp=$package/[^ }]*(ExceptionActivity|ShowErrorActivity)"
if grep -E -A 30 "Process: $package(,|:)|ANR in $package|$crash_screen" logcat.txt; then
  echo "::error title=Smoke test::$package crashed or stopped responding after launch."
  exit 1
fi
if ! adb shell pidof "$package" > /dev/null; then
  echo "::error title=Smoke test::$package is no longer running after launch."
  exit 1
fi
echo "$package was still running ${settle_seconds}s after launch, with no crash in the log."
