package com.latinpoc.learner

import com.latinpoc.learner.TestPacks.bookJson
import com.latinpoc.learner.TestPacks.fakeAssets
import com.latinpoc.learner.TestPacks.glossesJson
import com.latinpoc.learner.TestPacks.gzip
import com.latinpoc.learner.data.Gloss
import com.latinpoc.learner.data.GlossDisplay
import com.latinpoc.learner.data.PackRepository
import com.latinpoc.learner.data.Token
import com.latinpoc.learner.ui.LoadUiCopy
import java.io.IOException
import kotlinx.coroutines.runBlocking
import kotlinx.serialization.SerializationException
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertNull
import org.junit.Assert.assertSame
import org.junit.Assert.assertTrue
import org.junit.Assert.fail
import org.junit.Test

class LoadUiInvariantTest {

    @Test
    fun catalogFirstLoad_leavesGlossesAndBooksCold() = runBlocking {
        val repo = PackRepository.loadWithOpener(fakeAssets().opener)
        assertEquals("0.1.19-poc-test", repo.metaVersion)
        assertEquals(listOf("Gen"), repo.bookSummaries.map { it.osis })
        assertFalse(repo.glossesReady)
        assertNull(repo.gloss("curated:deus"))
        assertFalse(repo.isBookLoaded("Gen"))
        assertNull(repo.verse("Gen.1.1"))
    }

    @Test
    fun catalogFirstLoad_readsOnlyCatalog() = runBlocking {
        val assets = fakeAssets()
        PackRepository.loadWithOpener(assets.opener)
        assertEquals(listOf("data/catalog.json"), assets.opens)
    }

    @Test
    fun loadFailure_missingCatalog_throwsNamingTheAsset() {
        val assets = fakeAssets()
        assets.files.remove("data/catalog.json")
        val error = runCatching { runBlocking { PackRepository.loadWithOpener(assets.opener) } }
            .exceptionOrNull()
        assertTrue(error is IOException)
        assertTrue(LoadUiCopy.errorDetail(error!!).contains("data/catalog.json"))
    }

    @Test
    fun loadFailure_malformedCatalog_throwsSerializationError() {
        val assets = fakeAssets("data/catalog.json" to "{not json".toByteArray())
        val error = runCatching { runBlocking { PackRepository.loadWithOpener(assets.opener) } }
            .exceptionOrNull()
        assertTrue(error is SerializationException)
        assertTrue(LoadUiCopy.errorDetail(error!!).isNotBlank())
    }

    @Test
    fun ensureGlosses_loadsOnceThenShortCircuits() = runBlocking {
        val assets = fakeAssets()
        val repo = PackRepository.loadWithOpener(assets.opener)

        val first = repo.ensureGlosses()
        val second = repo.ensureGlosses()

        assertTrue(repo.glossesReady)
        assertSame(first, second)
        assertEquals("God", repo.gloss("curated:deus")!!.primary)
        assertEquals(1, assets.opens.count { it == "data/glosses.json" })
    }

    @Test
    fun ensureGlosses_failureLeavesNotReady_thenRetrySucceeds() = runBlocking {
        val assets = fakeAssets()
        val glossBytes = assets.files.remove("data/glosses.json")!!
        val repo = PackRepository.loadWithOpener(assets.opener)

        val error = runCatching { repo.ensureGlosses() }.exceptionOrNull()
        assertTrue(error is IOException)
        assertFalse(repo.glossesReady)
        assertNull(repo.gloss("curated:deus"))

        assets.files["data/glosses.json"] = glossBytes
        repo.ensureGlosses()
        assertTrue(repo.glossesReady)
        assertEquals("God", repo.gloss("curated:deus")!!.primary)
    }

    @Test
    fun ensureBook_indexesVersesAndIsIdempotent() = runBlocking {
        val repo = PackRepository.loadWithOpener(fakeAssets().opener)
        val pack = repo.ensureBook("Gen")

        assertTrue(repo.isBookLoaded("Gen"))
        assertEquals(1, pack.chapters.size)
        assertEquals(2, pack.verses.size)
        assertEquals("Deus", repo.verse("Gen.1.1")!!.latin)
        assertEquals(2, repo.verse("Gen.1.2")!!.verse)
        assertEquals(listOf("Gen.1.1", "Gen.1.2"), repo.versesInChapter("Gen", 1).map { it.id })
        assertSame(pack, repo.ensureBook("Gen"))
    }

    @Test
    fun ensureBook_prefersGzipAssetOverPlain() = runBlocking {
        val gzBook = bookJson.replace("\"latin\": \"Deus\"", "\"latin\": \"DeusGz\"")
        val assets = fakeAssets("data/books/Gen.json.gz" to gzip(gzBook))
        val repo = PackRepository.loadWithOpener(assets.opener)

        repo.ensureBook("Gen")

        assertEquals("DeusGz", repo.verse("Gen.1.1")!!.latin)
        assertFalse("data/books/Gen.json" in assets.opens)
    }

    @Test
    fun ensureGlosses_prefersGzipAssetOverPlain() = runBlocking {
        val gzGlosses = glossesJson.replace("\"primary\": \"God\"", "\"primary\": \"GodGz\"")
        val assets = fakeAssets("data/glosses.json.gz" to gzip(gzGlosses))
        val repo = PackRepository.loadWithOpener(assets.opener)

        repo.ensureGlosses()

        assertEquals("GodGz", repo.gloss("curated:deus")!!.primary)
        assertFalse("data/glosses.json" in assets.opens)
    }

    @Test
    fun ensureBook_missingAsset_throwsAndStaysUnloaded_thenRetrySucceeds() = runBlocking {
        val assets = fakeAssets()
        val bookBytes = assets.files.remove("data/books/Gen.json")!!
        val repo = PackRepository.loadWithOpener(assets.opener)

        val error = runCatching { repo.ensureBook("Gen") }.exceptionOrNull()
        assertTrue(error is IOException)
        assertFalse(repo.isBookLoaded("Gen"))
        assertNull(repo.verse("Gen.1.1"))

        assets.files["data/books/Gen.json"] = bookBytes
        repo.ensureBook("Gen")
        assertNotNull(repo.verse("Gen.1.1"))
    }

    @Test
    fun ensureBook_unknownBook_failsWithoutOpeningAssets() = runBlocking {
        val assets = fakeAssets()
        val repo = PackRepository.loadWithOpener(assets.opener)
        val opensBefore = assets.opens.size

        try {
            repo.ensureBook("Exo")
            fail("expected unknown book error")
        } catch (e: IllegalStateException) {
            assertTrue(e.message!!.contains("Exo"))
        }
        assertEquals(opensBefore, assets.opens.size)
    }

    @Test
    fun glossDisplay_nullStubPendingCurated() {
        val token = Token(
            la = "Deus",
            phonetic = "dé-us",
            glossId = "curated:deus"
        )

        val nullShown = GlossDisplay.forToken(token, null)
        assertEquals("[no gloss]", nullShown.primary)
        assertTrue(nullShown.policyNote!!.contains("unresolved", ignoreCase = true))
        assertEquals("", nullShown.source)

        val stub = Gloss(id = "stub:xyz", primary = "xyz", source = "stub")
        val stubShown = GlossDisplay.forToken(token.copy(la = "xyz", glossId = "stub:xyz"), stub)
        assertEquals("xyz", stubShown.primary)
        assertTrue(stubShown.policyNote!!.contains("Stub", ignoreCase = true))

        val curated = Gloss(
            id = "curated:deus",
            primary = "God",
            senses = listOf("God"),
            source = "curated",
            definition = "the true God",
            note = "Biblical primary"
        )
        val pendingShown = GlossDisplay.forToken(token.copy(phoneticPending = true), curated)
        assertEquals("God", pendingShown.primary)
        assertTrue(pendingShown.policyNote!!.contains("Phonetic", ignoreCase = true))
        assertTrue(pendingShown.policyNote!!.contains("pending", ignoreCase = true))

        val curatedShown = GlossDisplay.forToken(token, curated)
        assertEquals("God", curatedShown.primary)
        assertEquals(listOf("God"), curatedShown.senses)
        assertEquals("the true God", curatedShown.definition)
        assertEquals("curated", curatedShown.source)
        assertEquals("Biblical primary", curatedShown.policyNote)
    }

    @Test
    fun errorCopy_titleThenDetailFromThrowable() {
        assertEquals("Could not load catalog", LoadUiCopy.CATALOG_ERROR_TITLE)
        assertEquals("boom", LoadUiCopy.errorDetail(IOException("boom")))
        assertEquals(LoadUiCopy.DEFAULT_ERROR_DETAIL, LoadUiCopy.errorDetail(IllegalStateException()))
        assertEquals("Failed to load pack", LoadUiCopy.DEFAULT_ERROR_DETAIL)
    }
}
