package com.latinpoc.learner

import com.latinpoc.learner.TestPacks.fakeAssets
import com.latinpoc.learner.data.PackRepository
import com.latinpoc.learner.ui.LoadUiCopy
import com.latinpoc.learner.ui.LoadUiState
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Test

class LoadUiStateTest {

    private val repo = runBlocking { PackRepository.loadWithOpener(fakeAssets().opener) }

    @Test
    fun noRepoNoError_isLoading() {
        assertEquals(LoadUiState.Loading, LoadUiState.from(null, null))
    }

    @Test
    fun noRepoWithError_isErrorWithCatalogTitleAndDetail() {
        assertEquals(
            LoadUiState.Error(LoadUiCopy.CATALOG_ERROR_TITLE, "boom"),
            LoadUiState.from(null, "boom")
        )
    }

    @Test
    fun repoPresent_isReady() {
        assertEquals(LoadUiState.Ready(repo), LoadUiState.from(repo, null))
    }

    @Test
    fun repoWinsOverStaleError() {
        assertEquals(LoadUiState.Ready(repo), LoadUiState.from(repo, "stale"))
    }

    @Test
    fun errorTitleIsLoadErrorWording() {
        val state = LoadUiState.from(null, "x") as LoadUiState.Error
        assertEquals("Could not load catalog", state.title)
    }
}
