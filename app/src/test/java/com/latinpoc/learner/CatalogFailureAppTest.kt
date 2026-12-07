package com.latinpoc.learner

import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithText
import com.latinpoc.learner.data.PackRepository
import com.latinpoc.learner.navigation.LatinNavGraph
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import java.io.IOException

class FailingLatinApp : LatinApp() {
    override suspend fun loadRepository(): PackRepository =
        throw IOException("Missing asset (tried: data/catalog.json)")
}

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34], application = FailingLatinApp::class)
class CatalogFailureAppTest {

    @get:Rule
    val compose = createComposeRule()

    @Test
    fun catalogFailureInTheRealApp_reachesTheErrorScreen_notAnEndlessSpinner() {
        compose.setContent { LatinNavGraph() }

        compose.waitUntil(10_000) {
            compose.onAllNodesWithText("Could not load catalog").fetchSemanticsNodes().isNotEmpty()
        }
        compose.onNodeWithText("Missing asset (tried: data/catalog.json)").assertExists()
        compose.onNodeWithText("Loading Latin catalog…").assertDoesNotExist()
    }
}
