/*
 * Nextcloud - Android Client
 *
 * SPDX-FileCopyrightText: 2026 Nextcloud GmbH and Nextcloud contributors
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */
package com.nextcloud.utils.extensions

import com.owncloud.android.datamodel.Template

fun Template.fileNameFor(typedName: String): String =
    if (typedName.endsWith(extension)) typedName else "$typedName.$extension"
