/*
 * Nextcloud - Android Client
 *
 * SPDX-FileCopyrightText: 2026 Nextcloud GmbH and Nextcloud contributors
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */
package com.nextcloud.client.logger

import org.junit.Assert.assertNull
import org.junit.Assert.assertSame
import org.junit.Assert.assertTrue
import org.junit.Test
import org.mockito.kotlin.mock

class LogAdapterSelectorTest {

    private val logger: Logger = mock()

    @Test
    fun `release build without app logging is silenced`() {
        val adapter = LogAdapterSelector.select(isLogEnabled = false, isDebugBuild = false, logger = logger)

        assertSame(SilentLogAdapter, adapter)
    }

    @Test
    fun `debug build without app logging keeps the library default`() {
        assertNull(LogAdapterSelector.select(isLogEnabled = false, isDebugBuild = true, logger = logger))
    }

    @Test
    fun `app logging redirects to the app logger`() {
        val adapter = LogAdapterSelector.select(isLogEnabled = true, isDebugBuild = false, logger = logger)

        assertTrue(adapter is LegacyLoggerAdapter)
    }
}
