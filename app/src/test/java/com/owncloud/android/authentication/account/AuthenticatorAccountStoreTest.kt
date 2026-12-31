/*
 * Nextcloud - Android Client
 *
 * SPDX-FileCopyrightText: 2026 XeniaCloud
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */
package com.owncloud.android.authentication.account

import android.accounts.Account
import android.accounts.AccountManager
import android.content.Context
import com.nextcloud.client.account.User
import com.nextcloud.client.account.UserAccountManager
import com.owncloud.android.datamodel.ArbitraryDataProvider
import com.owncloud.android.lib.common.OwnCloudAccount
import com.owncloud.android.lib.common.OwnCloudClientManager
import com.owncloud.android.lib.common.OwnCloudClientManagerFactory
import com.owncloud.android.lib.common.UserInfo
import com.owncloud.android.operations.GetServerInfoOperation.ServerInfo
import com.owncloud.android.utils.PushUtils
import org.junit.Test
import org.mockito.Mockito
import org.mockito.kotlin.mock
import org.mockito.kotlin.verify
import org.mockito.kotlin.whenever

class AuthenticatorAccountStoreTest {
    private val user = mock<User> { on { isAnonymous }.thenReturn(false) }
    private val userAccountManager = mock<UserAccountManager>()
    private val arbitraryDataProvider = mock<ArbitraryDataProvider>()
    private val store by lazy {
        whenever(userAccountManager.user).thenReturn(user)
        AuthenticatorAccountStore(mock<Context>(), mock<AccountManager>(), userAccountManager, arbitraryDataProvider)
    }

    private val account = mock<Account>().also {
        Account::class.java.getField("name").apply { isAccessible = true }.set(it, ACCOUNT_NAME)
    }

    @Test
    fun addingAnAccountDropsTheLeftoverPushRegistration() {
        val serverInfo = ServerInfo().apply { mVersion = mock() }

        store.addAccount(account, "app-password", "login", serverInfo, mock<UserInfo>())

        verify(arbitraryDataProvider).deleteKeyForAccount(ACCOUNT_NAME, PushUtils.KEY_PUSH)
    }

    @Test
    fun updatingTheSignInDropsThePushRegistration() {
        Mockito.mockConstruction(OwnCloudAccount::class.java).use {
            Mockito.mockStatic(OwnCloudClientManagerFactory::class.java).use { factory ->
                factory.`when`<OwnCloudClientManager> {
                    OwnCloudClientManagerFactory.getDefaultSingleton()
                }.thenReturn(mock())

                store.updateCredentials(account, "new-app-password")
            }
        }

        verify(arbitraryDataProvider).deleteKeyForAccount(ACCOUNT_NAME, PushUtils.KEY_PUSH)
    }

    companion object {
        private const val ACCOUNT_NAME = "user@example.com"
    }
}
