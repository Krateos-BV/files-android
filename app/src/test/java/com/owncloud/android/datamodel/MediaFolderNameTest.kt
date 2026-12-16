/*
 * Nextcloud - Android Client
 *
 * SPDX-FileCopyrightText: 2026 Nextcloud GmbH and Nextcloud contributors
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */
package com.owncloud.android.datamodel

import org.junit.Assert.assertEquals
import org.junit.Test

class MediaFolderNameTest {

    private val absolutePath = "/storage/emulated/0/Pictures"

    @Test
    fun `bucket display name is used when present`() {
        assertEquals("Screenshots", resolveMediaFolderName("Screenshots", absolutePath))
    }

    @Test
    fun `missing bucket display name falls back to the folder name on disk`() {
        assertEquals("Pictures", resolveMediaFolderName(null, absolutePath))
    }

    @Test
    fun `blank bucket display name falls back to the folder name on disk`() {
        assertEquals("Pictures", resolveMediaFolderName(" ", absolutePath))
    }
}
