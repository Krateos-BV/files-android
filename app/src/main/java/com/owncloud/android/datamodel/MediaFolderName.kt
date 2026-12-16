/*
 * Nextcloud - Android Client
 *
 * SPDX-FileCopyrightText: 2026 Nextcloud GmbH and Nextcloud contributors
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */
package com.owncloud.android.datamodel

import java.io.File

fun resolveMediaFolderName(bucketDisplayName: String?, absolutePath: String): String =
    bucketDisplayName?.takeIf { it.isNotBlank() } ?: File(absolutePath).name
