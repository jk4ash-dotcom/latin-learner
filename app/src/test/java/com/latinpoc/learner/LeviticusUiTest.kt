package com.latinpoc.learner

import androidx.compose.ui.test.hasScrollAction
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import androidx.compose.ui.test.performScrollTo
import androidx.compose.ui.test.performScrollToNode
import com.latinpoc.learner.navigation.LatinNavGraph
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class LeviticusUiTest {

    @get:Rule
    val compose = HostedComposeRule()

    private fun tapWhenShown(text: String) {
        compose.waitUntil(10_000) { compose.onAllNodesWithText(text).fetchSemanticsNodes().isNotEmpty() }
        compose.onAllNodesWithText(text)[0].performClick()
        compose.waitForIdle()
    }

    private fun tapChip(text: String) {
        compose.onAllNodesWithText(text)[0].performScrollTo().performClick()
        compose.waitForIdle()
    }

    private fun openLeviticusOneOne() {
        compose.setContent { LatinNavGraph() }
        compose.waitUntil(10_000) { compose.onAllNodesWithText("Leviticus").fetchSemanticsNodes().isNotEmpty() }
        compose.onNode(hasScrollAction()).performScrollToNode(hasText("Leviticus"))
        tapWhenShown("Leviticus")
        compose.waitUntil(10_000) { compose.onAllNodesWithText("Leviticus 1").fetchSemanticsNodes().isNotEmpty() }
        compose.onNode(hasScrollAction()).performScrollToNode(hasText("Leviticus 1"))
        tapWhenShown("Leviticus 1")
        compose.waitUntil(10_000) { compose.onAllNodesWithText("1:1").fetchSemanticsNodes().isNotEmpty() }
        compose.onNode(hasScrollAction()).performScrollToNode(hasText("1:1"))
        tapWhenShown("1:1")
        compose.waitUntil(10_000) { compose.onAllNodesWithText("Leviticus 1:1").fetchSemanticsNodes().isNotEmpty() }
    }

    @Test
    fun homeListsLeviticusWithItsCounts() {
        compose.setContent { LatinNavGraph() }

        compose.waitUntil(10_000) { compose.onAllNodesWithText("Leviticus").fetchSemanticsNodes().isNotEmpty() }
        compose.onNode(hasScrollAction()).performScrollToNode(hasText("27 chapters · 858 verses"))
        compose.onNodeWithText("27 chapters · 858 verses").assertExists()
    }

    @Test
    fun aFormGlossedInEarlierBooksShowsItsGloss() {
        openLeviticusOneOne()

        tapChip("locutus")
        compose.onNodeWithText("having spoken / spoke").assertExists()
    }

    @Test
    fun aFormScribaReviewedShowsHerGloss() {
        openLeviticusOneOne()

        tapChip("tabernaculo")
        compose.onNodeWithText("tent (of meeting)").assertExists()
        compose.onNodeWithText("[pending review]").assertDoesNotExist()
        compose.onNodeWithText("Stub — pending review.").assertDoesNotExist()
    }
}
