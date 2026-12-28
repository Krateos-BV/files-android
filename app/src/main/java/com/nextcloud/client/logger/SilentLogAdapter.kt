/*
 * Nextcloud - Android Client
 *
 * SPDX-FileCopyrightText: 2026 Nextcloud GmbH and Nextcloud contributors
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */
package com.nextcloud.client.logger

import com.owncloud.android.lib.common.utils.Log_OC

object SilentLogAdapter : Log_OC.Adapter {
    override fun i(tag: String?, message: String?) = Unit
    override fun d(tag: String?, message: String?) = Unit
    override fun d(tag: String?, message: String?, e: Exception?) = Unit
    override fun e(tag: String?, message: String?) = Unit
    override fun e(tag: String?, message: String?, t: Throwable?) = Unit
    override fun v(tag: String?, message: String?) = Unit
    override fun w(tag: String?, message: String?) = Unit
    override fun wtf(tag: String?, message: String?) = Unit
}
