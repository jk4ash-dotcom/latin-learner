package com.latinpoc.learner

import com.latinpoc.learner.TestPacks.fakeAssets
import com.latinpoc.learner.data.PackRepository
import com.latinpoc.learner.ui.LoadUiCopy
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.Job
import kotlinx.coroutines.awaitCancellation
import kotlinx.coroutines.cancelAndJoin
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertSame
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.IOException

class CatalogLoaderTest {

    private fun loader(load: suspend () -> PackRepository) =
        CatalogLoader(CoroutineScope(Job() + Dispatchers.Unconfined), load)

    @Test
    fun throwingLoader_publishesErrorDetailAndNoRepository() = runBlocking {
        val catalog = loader { throw IOException("Missing asset (tried: data/catalog.json)") }

        catalog.start().join()

        assertEquals("Missing asset (tried: data/catalog.json)", catalog.loadError.value)
        assertNull(catalog.repository.value)
    }

    @Test
    fun nullMessageFailure_publishesDefaultDetail() = runBlocking {
        val catalog = loader { throw IllegalStateException() }

        catalog.start().join()

        assertEquals(LoadUiCopy.DEFAULT_ERROR_DETAIL, catalog.loadError.value)
    }

    @Test
    fun successfulLoad_publishesRepositoryAndWarmsGlosses() = runBlocking {
        val repo = PackRepository.loadWithOpener(fakeAssets().opener)
        val catalog = loader { repo }

        catalog.start().join()

        assertSame(repo, catalog.repository.value)
        assertNull(catalog.loadError.value)
        assertTrue(repo.glossesReady)
    }

    @Test
    fun glossWarmupFailure_keepsRepositoryAndRaisesNoError() = runBlocking {
        val assets = fakeAssets()
        assets.files.remove("data/glosses.json")
        val repo = PackRepository.loadWithOpener(assets.opener)
        val catalog = loader { repo }

        val job = catalog.start()
        job.join()

        assertSame(repo, catalog.repository.value)
        assertNull(catalog.loadError.value)
        assertFalse(repo.glossesReady)
        assertFalse("warm-up failure must not cancel the loader", job.isCancelled)
    }

    @Test
    fun cancelledLoad_raisesNoErrorAndNoRepository() = runBlocking {
        val catalog = loader { awaitCancellation() }

        val job = catalog.start()
        job.cancelAndJoin()

        assertNull(catalog.loadError.value)
        assertNull(catalog.repository.value)
    }
}
