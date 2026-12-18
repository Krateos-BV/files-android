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

    private val storageRootPath = "/storage/emulated/0"
    private val storageRootName = "Internal storage"
    private val picturesPath = "$storageRootPath/Pictures"

    private fun resolve(bucketDisplayName: String?, absolutePath: String) =
        resolveMediaFolderName(bucketDisplayName, absolutePath, storageRootPath, storageRootName)

    @Test
    fun `bucket display name is used when present`() {
        assertEquals("Screenshots", resolve("Screenshots", picturesPath))
    }

    @Test
    fun `missing bucket display name falls back to the folder name on disk`() {
        assertEquals("Pictures", resolve(null, picturesPath))
    }

    @Test
    fun `blank bucket display name falls back to the folder name on disk`() {
        assertEquals("Pictures", resolve(" ", picturesPath))
    }

    @Test
    fun `storage root without bucket display name gets the storage root name`() {
        assertEquals(storageRootName, resolve(null, storageRootPath))
    }

    @Test
    fun `storage root path with trailing separator gets the storage root name`() {
        assertEquals(storageRootName, resolve(null, "$storageRootPath/"))
    }
}
