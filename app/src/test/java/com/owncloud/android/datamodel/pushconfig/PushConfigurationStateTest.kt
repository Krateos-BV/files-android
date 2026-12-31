/*
 * Nextcloud - Android Client
 *
 * SPDX-FileCopyrightText: 2026 XeniaCloud
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */
package com.owncloud.android.datamodel.pushconfig

import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class PushConfigurationStateTest {
    private fun state(shouldBeDeleted: Boolean) =
        PushConfigurationState("token", "device", "signature", "key", shouldBeDeleted)

    @Test
    fun registrationWithCurrentTokenIsUpToDate() {
        assertTrue(state(shouldBeDeleted = false).isUpToDate("token"))
    }

    @Test
    fun registrationWithOldTokenIsNotUpToDate() {
        assertFalse(state(shouldBeDeleted = false).isUpToDate("new-token"))
    }

    @Test
    fun registrationLeftByARemovedAccountIsNotUpToDate() {
        assertFalse(state(shouldBeDeleted = true).isUpToDate("token"))
    }

    @Test
    fun storedLeftoverRecordIsStillReadAndNotUpToDate() {
        val stored = PushConfigurationState.toJson(state(shouldBeDeleted = true))

        assertFalse(PushConfigurationState.fromJson(stored).isUpToDate("token"))
    }
}
