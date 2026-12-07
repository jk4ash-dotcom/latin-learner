package com.latinpoc.learner

import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.hasText
import androidx.compose.ui.test.onNodeWithText
import com.latinpoc.learner.TestPacks.fakeAssets
import com.latinpoc.learner.data.PackRepository
import com.latinpoc.learner.navigation.LatinNavGraph
import com.latinpoc.learner.navigation.LatinNavHost
import com.latinpoc.learner.navigation.Routes
import com.latinpoc.learner.ui.LoadUiCopy
import com.latinpoc.learner.ui.LoadUiState
import kotlinx.coroutines.runBlocking
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class NavGraphUiTest {

    @get:Rule
    val compose = createComposeRule()

    private fun repoWhoseBookLoadThrowsWithoutMessage(): PackRepository = runBlocking {
        val assets = fakeAssets()
        PackRepository.loadWithOpener { path ->
            if (path.startsWith("data/books/")) throw IllegalStateException()
            assets.opener(path)
        }
    }

    @Test
    fun loadingState_showsLoadingText() {
        compose.setContent { LatinNavHost(LoadUiState.Loading) }

        compose.onNodeWithText("Loading Latin catalog…").assertExists()
        compose.onNodeWithText("Could not load catalog").assertDoesNotExist()
    }

    @Test
    fun errorState_showsErrorTitleAndDetail() {
        compose.setContent {
            LatinNavHost(LoadUiState.from(null, "Missing asset (tried: data/catalog.json)"))
        }

        compose.onNodeWithText("Could not load catalog").assertExists()
        compose.onNodeWithText("Missing asset (tried: data/catalog.json)").assertExists()
        compose.onNodeWithText("Loading Latin catalog…").assertDoesNotExist()
    }

    @Test
    fun readyState_showsHomeNotLoadStatus() {
        val repo = runBlocking { PackRepository.loadWithOpener(fakeAssets().opener) }
        compose.setContent { LatinNavHost(LoadUiState.from(repo, null)) }

        compose.onNodeWithText("Latin Learner").assertExists()
        compose.onNodeWithText("Loading Latin catalog…").assertDoesNotExist()
        compose.onNodeWithText("Could not load catalog").assertDoesNotExist()
    }

    @Test
    fun latinNavGraph_withRealApp_loadsShippedPackToHome() {
        compose.setContent { LatinNavGraph() }

        compose.waitUntil(10_000) {
            compose.onAllNodesWithText("Latin Learner").fetchSemanticsNodes().isNotEmpty()
        }
        compose.onNodeWithText("Loading Latin catalog…").assertDoesNotExist()
    }

    private fun assertNullMessageFailureShowsDefaultDetail(startDestination: String) {
        val repo = repoWhoseBookLoadThrowsWithoutMessage()
        compose.setContent { LatinNavHost(LoadUiState.Ready(repo), startDestination) }

        compose.waitUntil(5_000) {
            compose.onAllNodesWithText(LoadUiCopy.DEFAULT_ERROR_DETAIL).fetchSemanticsNodes().isNotEmpty()
        }
    }

    @Test
    fun bookScreen_nullMessageFailure_showsDefaultDetail() =
        assertNullMessageFailureShowsDefaultDetail(Routes.book("Gen"))

    @Test
    fun chapterScreen_nullMessageFailure_showsDefaultDetail() =
        assertNullMessageFailureShowsDefaultDetail(Routes.chapter("Gen", 1))

    @Test
    fun verseScreen_nullMessageFailure_showsDefaultDetail() =
        assertNullMessageFailureShowsDefaultDetail(Routes.verse("Gen.1.1"))

    @Test
    fun verseScreen_glossLoadFailure_showsTheErrorInsteadOfSilentlyMissingGlosses() {
        val assets = fakeAssets()
        assets.files.remove("data/glosses.json")
        val repo = runBlocking { PackRepository.loadWithOpener(assets.opener) }
        compose.setContent { LatinNavHost(LoadUiState.Ready(repo), Routes.verse("Gen.1.1")) }

        compose.waitUntil(5_000) {
            compose.onAllNodes(hasText("Missing asset", substring = true)).fetchSemanticsNodes().isNotEmpty()
        }
        compose.onNodeWithText("[no gloss]").assertDoesNotExist()
    }
}
