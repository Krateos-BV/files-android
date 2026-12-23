/*
 * Nextcloud - Android Client
 *
 * SPDX-FileCopyrightText: 2026 Nextcloud GmbH and Nextcloud contributors
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */
package com.owncloud.android.authentication.loginflow

import android.app.Activity

fun Activity.leaveCancelledLoginFlow(hasServerUrlInput: Boolean) {
    if (hasServerUrlInput) recreate() else finish()
}
