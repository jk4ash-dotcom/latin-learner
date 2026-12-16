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
class DeuteronomyUiTest {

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

    private fun openDeuteronomyOneOne() {
        compose.setContent { LatinNavGraph() }
        compose.waitUntil(10_000) { compose.onAllNodesWithText("Genesis").fetchSemanticsNodes().isNotEmpty() }
        compose.onNode(hasScrollAction()).performScrollToNode(hasText("Deuteronomy"))
        tapWhenShown("Deuteronomy")
        compose.waitUntil(10_000) { compose.onAllNodesWithText("Deuteronomy 1").fetchSemanticsNodes().isNotEmpty() }
        compose.onNode(hasScrollAction()).performScrollToNode(hasText("Deuteronomy 1"))
        tapWhenShown("Deuteronomy 1")
        compose.waitUntil(10_000) { compose.onAllNodesWithText("1:1").fetchSemanticsNodes().isNotEmpty() }
        compose.onNode(hasScrollAction()).performScrollToNode(hasText("1:1"))
        tapWhenShown("1:1")
        compose.waitUntil(10_000) { compose.onAllNodesWithText("Deuteronomy 1:1").fetchSemanticsNodes().isNotEmpty() }
    }

    @Test
    fun homeListsDeuteronomyWithItsCounts() {
        compose.setContent { LatinNavGraph() }

        compose.waitUntil(10_000) { compose.onAllNodesWithText("Genesis").fetchSemanticsNodes().isNotEmpty() }
        compose.onNode(hasScrollAction()).performScrollToNode(hasText("34 chapters · 959 verses"))
        compose.onNodeWithText("34 chapters · 959 verses").assertExists()
    }

    @Test
    fun aFormGlossedInEarlierBooksShowsItsGloss() {
        openDeuteronomyOneOne()

        tapChip("locutus")
        compose.onNodeWithText("spoke").assertExists()
    }

    @Test
    fun aFormScribaReviewedForDeuteronomyShowsHerGloss() {
        openDeuteronomyOneOne()

        tapChip("plurimum")
        compose.onNodeWithText("very much").assertExists()
        compose.onNodeWithText("[pending review]").assertDoesNotExist()
        compose.onNodeWithText("Stub — pending review.").assertDoesNotExist()
    }
}
