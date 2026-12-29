/*
 * Nextcloud - Android Client
 *
 * SPDX-FileCopyrightText: 2026 Nextcloud GmbH and Nextcloud contributors
 * SPDX-License-Identifier: AGPL-3.0-or-later
 */
package com.nextcloud.utils.extensions

import com.owncloud.android.datamodel.Template
import org.junit.Assert.assertEquals
import org.junit.Test

class TemplateExtensionsTest {

    private val template = Template(1L, "Blank", "", Template.Type.DOCUMENT, "docx")

    @Test
    fun `appends the template extension to a bare name`() {
        assertEquals("Report.docx", template.fileNameFor("Report"))
    }

    @Test
    fun `keeps a name that already carries the extension`() {
        assertEquals("Report.docx", template.fileNameFor("Report.docx"))
    }
}
