/*
 * Nextcloud - Android Client
 *
 * SPDX-FileCopyrightText: 2026 Nextcloud GmbH and Nextcloud contributors
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */
package com.nextcloud.client.logger

import com.owncloud.android.lib.common.utils.Log_OC

object LogAdapterSelector {
    fun select(isLogEnabled: Boolean, isDebugBuild: Boolean, logger: Logger): Log_OC.Adapter? = when {
        isLogEnabled -> LegacyLoggerAdapter(logger)
        isDebugBuild -> null
        else -> SilentLogAdapter
    }
}
