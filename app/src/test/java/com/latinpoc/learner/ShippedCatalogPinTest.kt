package com.latinpoc.learner

import com.latinpoc.learner.data.PackRepository
import com.latinpoc.learner.ui.AboutCopy
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.BeforeClass
import org.junit.Test
import java.io.File
import java.io.FileNotFoundException

class ShippedCatalogPinTest {

    companion object {
        private lateinit var repo: PackRepository

        @JvmStatic
        @BeforeClass
        fun loadShippedPack() {
            val assets = File("src/main/assets")
            repo = runBlocking {
                PackRepository.loadWithOpener { path ->
                    val file = File(assets, path)
                    if (!file.isFile) throw FileNotFoundException(path)
                    file.inputStream()
                }.also {
                    it.ensureBook("Gen")
                    it.ensureBook("Exo")
                    it.ensureGlosses()
                }
            }
        }
    }

    private val tokens
        get() = repo.bookSummaries.flatMap { repo.chaptersFor(it.osis) }.flatMap { it.verseIds }.flatMap { repo.verse(it)!!.words }

    @Test
    fun catalogVersionIsPinnedAndMatchesTheApp() {
        assertEquals("0.1.20-poc", repo.metaVersion)
        assertEquals(BuildConfig.VERSION_NAME, repo.metaVersion)
        assertEquals(repo.metaVersion, runBlocking { repo.ensureBook("Gen") }.meta.version)
    }

    @Test
    fun catalogTotalsMatchTheShippedData() {
        val totals = repo.catalog.totals
        assertEquals(listOf("Gen" to 50, "Exo" to 40), repo.bookSummaries.map { it.osis to it.chapters })
        assertEquals(repo.bookSummaries.size, totals.books)
        assertEquals(1530 + 1211, totals.verses)
        assertEquals(totals.verses, repo.bookSummaries.sumOf { it.verses })
        assertEquals(totals.verses, repo.bookSummaries.sumOf { b -> repo.chaptersFor(b.osis).sumOf { it.verseIds.size } })

        val glossIdsUsed = tokens.mapNotNull { it.glossId }.toSet()
        val glossEntries = runBlocking { repo.ensureGlosses() }
        assertEquals(totals.glosses, glossEntries.size)
        assertEquals(glossIdsUsed, glossEntries.keys)

        val stubs = tokens.count { it.glossId!!.startsWith("stub:") }
        val curated = tokens.count { it.glossId!!.startsWith("curated:") }
        assertEquals(totals.glossStubs, stubs)
        assertEquals(4576, stubs)
        assertEquals(totals.glossCurated, curated)
        assertEquals(tokens.size, totals.glossHits + totals.glossStubs)
        assertEquals(totals.phoneticPending, tokens.count { it.phoneticPending })
    }

    @Test
    fun aboutLineShowsTheShippedTotals() {
        val totals = repo.catalog.totals
        assertEquals("2 books · 2741 verses · ${totals.glosses} gloss entries", AboutCopy.totalsLine(totals))
    }
}
