/*
 * Nextcloud - Android Client
 *
 * SPDX-FileCopyrightText: 2026 Nextcloud GmbH and Nextcloud contributors
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */
package com.owncloud.android.datamodel

import java.io.File

fun resolveMediaFolderName(
    bucketDisplayName: String?,
    absolutePath: String,
    storageRootPath: String,
    storageRootName: String
): String {
    bucketDisplayName?.takeIf { it.isNotBlank() }?.let { return it }

    val folder = File(absolutePath)
    return if (folder == File(storageRootPath)) storageRootName else folder.name
}
