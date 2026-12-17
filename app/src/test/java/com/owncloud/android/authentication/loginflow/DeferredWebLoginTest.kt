/*
 * Nextcloud - Android Client
 *
 * SPDX-FileCopyrightText: 2026 Nextcloud GmbH and Nextcloud contributors
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */
package com.owncloud.android.authentication.loginflow

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Before
import org.junit.Test

class DeferredWebLoginTest {

    private val startedUrls = mutableListOf<String>()
    private lateinit var deferredWebLogin: DeferredWebLogin

    @Before
    fun setUp() {
        deferredWebLogin = DeferredWebLogin { startedUrls.add(it) }
    }

    @Test
    fun `starts login at once when onboarding is not shown`() {
        deferredWebLogin.start(LOGIN_URL, isOnboardingShown = false)

        assertEquals(listOf(LOGIN_URL), startedUrls)
        assertNull(deferredWebLogin.pendingUrl)
    }

    @Test
    fun `holds login back while onboarding is shown`() {
        deferredWebLogin.start(LOGIN_URL, isOnboardingShown = true)

        assertTrue(startedUrls.isEmpty())
        assertEquals(LOGIN_URL, deferredWebLogin.pendingUrl)
    }

    @Test
    fun `starts held login once onboarding closes`() {
        deferredWebLogin.start(LOGIN_URL, isOnboardingShown = true)

        deferredWebLogin.onOnboardingClosed(isLoginClosing = false)

        assertEquals(listOf(LOGIN_URL), startedUrls)
        assertNull(deferredWebLogin.pendingUrl)
    }

    @Test
    fun `drops held login when login screen closes with onboarding`() {
        deferredWebLogin.start(LOGIN_URL, isOnboardingShown = true)

        deferredWebLogin.onOnboardingClosed(isLoginClosing = true)

        assertTrue(startedUrls.isEmpty())
        assertNull(deferredWebLogin.pendingUrl)
    }

    @Test
    fun `starts login only once when onboarding result repeats`() {
        deferredWebLogin.start(LOGIN_URL, isOnboardingShown = true)

        deferredWebLogin.onOnboardingClosed(isLoginClosing = false)
        deferredWebLogin.onOnboardingClosed(isLoginClosing = false)

        assertEquals(listOf(LOGIN_URL), startedUrls)
    }

    private companion object {
        const val LOGIN_URL = "https://cloud.example.com/index.php/login/v2"
    }
}
