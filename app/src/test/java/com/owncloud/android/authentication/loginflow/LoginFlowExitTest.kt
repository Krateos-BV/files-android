/*
 * Nextcloud - Android Client
 *
 * SPDX-FileCopyrightText: 2026 Nextcloud GmbH and Nextcloud contributors
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */
package com.owncloud.android.authentication.loginflow

import android.app.Activity
import org.junit.Test
import org.mockito.Mockito.mock
import org.mockito.Mockito.never
import org.mockito.Mockito.verify

class LoginFlowExitTest {

    private val activity = mock(Activity::class.java)

    @Test
    fun `closes login when there is no server URL input to go back to`() {
        activity.leaveCancelledLoginFlow(hasServerUrlInput = false)

        verify(activity).finish()
        verify(activity, never()).recreate()
    }

    @Test
    fun `returns to the server URL input when the login started there`() {
        activity.leaveCancelledLoginFlow(hasServerUrlInput = true)

        verify(activity).recreate()
        verify(activity, never()).finish()
    }
}
