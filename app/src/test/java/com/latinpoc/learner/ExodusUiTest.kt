package com.latinpoc.learner

import androidx.compose.ui.test.hasScrollAction
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollToNode
import com.latinpoc.learner.navigation.LatinNavGraph
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class ExodusUiTest {

    @get:Rule
    val compose = HostedComposeRule()

    private fun tapWhenShown(text: String) {
        compose.waitUntil(10_000) { compose.onAllNodesWithText(text).fetchSemanticsNodes().isNotEmpty() }
        compose.onAllNodesWithText(text)[0].performClick()
        compose.waitForIdle()
    }

    private fun openExodusVerse(chapter: Int, verse: Int) {
        compose.setContent { LatinNavGraph() }
        compose.waitUntil(10_000) { compose.onAllNodesWithText("Exodus").fetchSemanticsNodes().isNotEmpty() }
        tapWhenShown("Exodus")
        compose.waitUntil(10_000) { compose.onAllNodesWithText("Exodus 1").fetchSemanticsNodes().isNotEmpty() }
        compose.onNode(hasScrollAction()).performScrollToNode(hasText("Exodus $chapter"))
        tapWhenShown("Exodus $chapter")
        compose.waitUntil(10_000) { compose.onAllNodesWithText("$chapter:1").fetchSemanticsNodes().isNotEmpty() }
        compose.onNode(hasScrollAction()).performScrollToNode(hasText("$chapter:$verse"))
        tapWhenShown("$chapter:$verse")
        compose.waitUntil(10_000) { compose.onAllNodesWithText("Exodus $chapter:$verse").fetchSemanticsNodes().isNotEmpty() }
    }

    @Test
    fun homeListsBothBooks() {
        compose.setContent { LatinNavGraph() }

        compose.waitUntil(10_000) { compose.onAllNodesWithText("Exodus").fetchSemanticsNodes().isNotEmpty() }
        compose.onNodeWithText("Genesis").assertExists()
        compose.onNodeWithText("40 chapters · 1211 verses").assertExists()
    }

    @Test
    fun aReviewedWaveOneFormShowsItsGloss() {
        openExodusVerse(1, 7)

        tapWhenShown("creverunt")
        compose.onNodeWithText("increased / grew").assertExists()
        compose.onNodeWithText("[pending review]").assertDoesNotExist()
    }

    @Test
    fun noExodusFormSaysPendingReview() {
        openExodusVerse(22, 18)

        tapWhenShown("Maleficos")
        compose.onNodeWithText("[pending review]").assertDoesNotExist()
        compose.onNodeWithText("Stub — pending review.").assertDoesNotExist()
    }

    @Test
    fun occidesCarriesSofersHebrewSenseAndNote() {
        openExodusVerse(20, 13)

        tapWhenShown("occides")
        compose.onNodeWithText("you shall (not) murder").assertExists()
        compose.onNode(hasText("ratsach", substring = true)).assertExists()
        compose.onNodeWithText("[pending review]").assertDoesNotExist()
    }

    @Test
    fun dominusAtThreeTwoShowsSofersDivineNameGloss() {
        openExodusVerse(3, 2)

        tapWhenShown("Dominus")
        compose.onNodeWithText("the LORD (YHWH)").assertExists()
        compose.onNodeWithText("[pending review]").assertDoesNotExist()
    }
}
