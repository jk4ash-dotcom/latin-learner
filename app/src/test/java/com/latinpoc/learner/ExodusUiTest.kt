package com.latinpoc.learner

import androidx.compose.ui.test.hasScrollAction
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.junit4.createComposeRule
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
    val compose = createComposeRule()

    private fun tapWhenShown(text: String) {
        compose.waitUntil(10_000) { compose.onAllNodesWithText(text).fetchSemanticsNodes().isNotEmpty() }
        compose.onAllNodesWithText(text)[0].performClick()
        compose.waitForIdle()
    }

    @Test
    fun homeLetsTheReaderPickExodusAndItsUnreviewedFormsSayPendingReview() {
        compose.setContent { LatinNavGraph() }

        compose.waitUntil(10_000) { compose.onAllNodesWithText("Exodus").fetchSemanticsNodes().isNotEmpty() }
        compose.onNodeWithText("Genesis").assertExists()
        compose.onNodeWithText("40 chapters · 1211 verses").assertExists()

        tapWhenShown("Exodus")
        tapWhenShown("Exodus 1")
        compose.waitUntil(10_000) { compose.onAllNodesWithText("1:1").fetchSemanticsNodes().isNotEmpty() }
        compose.onNode(hasScrollAction()).performScrollToNode(hasText("1:7"))
        tapWhenShown("1:7")
        compose.waitUntil(10_000) { compose.onAllNodesWithText("Exodus 1:7").fetchSemanticsNodes().isNotEmpty() }

        tapWhenShown("creverunt")
        compose.onNodeWithText("[pending review]").assertExists()
        compose.onNodeWithText("Stub — pending review.").assertExists()
    }
}
