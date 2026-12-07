package com.latinpoc.learner

import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onAllNodesWithText
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.performClick
import com.latinpoc.learner.TestPacks.fakeAssets
import com.latinpoc.learner.data.PackRepository
import com.latinpoc.learner.navigation.LatinNavHost
import com.latinpoc.learner.navigation.Routes
import com.latinpoc.learner.ui.LoadUiState
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.runBlocking
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config

@RunWith(RobolectricTestRunner::class)
@Config(sdk = [34])
class VersePendingPhoneticUiTest {

    @get:Rule
    val compose = createComposeRule()

    @Test
    fun pendingPhonetic_showsPendingReviewInTheTokenSheet() {
        val repo = runBlocking { PackRepository.loadOn(Dispatchers.Unconfined, fakeAssets().opener) }
        compose.setContent { LatinNavHost(LoadUiState.Ready(repo), Routes.verse("Gen.1.2")) }
        compose.waitForIdle()

        compose.onAllNodesWithText("xyz")[0].performClick()
        compose.waitForIdle()

        compose.onNodeWithText("ks · pending review").assertExists()
    }
}
