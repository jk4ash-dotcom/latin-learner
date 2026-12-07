package com.latinpoc.learner

import androidx.compose.ui.test.assertCountEquals
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithText
import com.latinpoc.learner.data.CatalogTotals
import com.latinpoc.learner.ui.AboutCopy
import com.latinpoc.learner.ui.screens.AboutScreen
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class AboutCopyTest {

    @get:Rule
    val compose = createComposeRule()

    @Test
    fun totalsLine_singularOnlyAtOne() {
        assertEquals(
            "1 book · 1 verse · 1 gloss entry",
            AboutCopy.totalsLine(CatalogTotals(books = 1, verses = 1, glosses = 1))
        )
        assertEquals(
            "2 books · 1530 verses · 4785 gloss entries",
            AboutCopy.totalsLine(CatalogTotals(books = 2, verses = 1530, glosses = 4785))
        )
        assertEquals(
            "0 books · 0 verses · 0 gloss entries",
            AboutCopy.totalsLine(CatalogTotals())
        )
    }

    @Test
    fun aboutScreen_oneBookIsSingular_andSecurityCopyHasNoInternalNotes() {
        compose.setContent {
            AboutScreen(
                version = "0.1.20-poc",
                scope = "Genesis only (POC)",
                totals = CatalogTotals(books = 1, verses = 1530, glosses = 4785),
                onBack = {}
            )
        }

        compose.onNodeWithText("1 book · 1530 verses · 4785 gloss entries.", substring = true).assertExists()
        compose.onNodeWithText("1 books", substring = true).assertDoesNotExist()
        compose.onNodeWithText("Works offline; no internet permission.").assertExists()
        compose.onNodeWithText("Pronunciations are reviewed for accuracy.", substring = true).assertExists()
        compose.onNodeWithText("Stubs are marked pending review.", substring = true).assertExists()
        for (internal in listOf("Argus", "emoji2", "EmojiCompatInitializer", "Scriba")) {
            compose.onAllNodes(hasText(internal, substring = true)).assertCountEquals(0)
        }
    }
}
