/*
 * Nextcloud - Android Client
 *
 * SPDX-FileCopyrightText: 2026 Nextcloud GmbH and Nextcloud contributors
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */
package com.owncloud.android.authentication.loginflow

class DeferredWebLogin(private val startLogin: (String) -> Unit) {

    var pendingUrl: String? = null
        private set

    fun start(url: String, isOnboardingShown: Boolean) {
        if (isOnboardingShown) {
            pendingUrl = url
            return
        }

        startLogin(url)
    }

    fun onOnboardingClosed(isLoginClosing: Boolean) {
        val url = pendingUrl ?: return
        pendingUrl = null
        if (isLoginClosing) {
            return
        }

        startLogin(url)
    }
}
