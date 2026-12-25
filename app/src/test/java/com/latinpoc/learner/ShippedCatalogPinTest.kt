package com.latinpoc.learner

import com.latinpoc.learner.data.BookTitles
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
                    it.ensureBook("Lev")
                    it.ensureBook("Num")
                    it.ensureBook("Deut")
                    it.ensureBook("Josh")
                    it.ensureBook("Judg")
                    it.ensureBook("Ruth")
                    it.ensureBook("1Sam")
                    it.ensureBook("2Sam")
                    it.ensureBook("1Kgs")
                    it.ensureBook("2Kgs")
                    it.ensureBook("1Chr")
                    it.ensureBook("2Chr")
                    it.ensureBook("Ezra")
                    it.ensureBook("Neh")
                    it.ensureBook("Tob")
                    it.ensureBook("Jdt")
                    it.ensureBook("Esth")
                    it.ensureBook("Job")
                    it.ensureBook("Ps")
                    it.ensureBook("Prov")
                    it.ensureBook("Eccl")
                    it.ensureBook("Song")
                    it.ensureBook("Wis")
                    it.ensureBook("Sir")
                    it.ensureBook("Isa")
                    it.ensureBook("Jer")
                    it.ensureBook("Lam")
                    it.ensureBook("Bar")
                    it.ensureBook("Ezek")
                    it.ensureBook("Dan")
                    it.ensureBook("Hos")
                    it.ensureBook("Joel")
                    it.ensureBook("Amos")
                    it.ensureBook("Obad")
                    it.ensureBook("Jonah")
                    it.ensureBook("Mic")
                    it.ensureBook("Nah")
                    it.ensureBook("Hab")
                    it.ensureBook("Zeph")
                    it.ensureBook("Hag")
                    it.ensureBook("Zech")
                    it.ensureBook("Mal")
                    it.ensureBook("1Macc")
                    it.ensureBook("2Macc")
                    it.ensureBook("Matt")
                    it.ensureBook("Mark")
                    it.ensureBook("Luke")
                    it.ensureBook("John")
                    it.ensureBook("Acts")
                    it.ensureBook("Rom")
                    it.ensureBook("1Cor")
                    it.ensureBook("2Cor")
                    it.ensureBook("Gal")
                    it.ensureBook("Eph")
                    it.ensureBook("Phil")
                    it.ensureBook("Col")
                    it.ensureBook("1Thess")
                    it.ensureBook("2Thess")
                    it.ensureBook("1Tim")
                    it.ensureBook("2Tim")
                    it.ensureBook("Titus")
                    it.ensureBook("Phlm")
                    it.ensureBook("Heb")
                    it.ensureBook("Jas")
                    it.ensureBook("1Pet")
                    it.ensureBook("2Pet")
                    it.ensureBook("1John")
                    it.ensureBook("2John")
                    it.ensureBook("3John")
                    it.ensureBook("Jude")
                    it.ensureBook("Rev")
                    it.ensureGlosses()
                }
            }
        }
    }

    private val tokens
        get() = repo.bookSummaries.flatMap { repo.chaptersFor(it.osis) }.flatMap { it.verseIds }.flatMap { repo.verse(it)!!.words }

    @Test
    fun catalogVersionIsPinnedAndMatchesTheApp() {
        assertEquals("0.1.73-poc", repo.metaVersion)
        assertEquals(74, BuildConfig.VERSION_CODE)
        assertEquals(BuildConfig.VERSION_NAME, repo.metaVersion)
        assertEquals("0.1.25-poc", runBlocking { repo.ensureBook("Deut") }.meta.version)
        assertEquals("0.1.26-poc", runBlocking { repo.ensureBook("Josh") }.meta.version)
        assertEquals("0.1.27-poc", runBlocking { repo.ensureBook("Judg") }.meta.version)
        assertEquals("0.1.28-poc", runBlocking { repo.ensureBook("Ruth") }.meta.version)
        assertEquals("0.1.29-poc", runBlocking { repo.ensureBook("1Sam") }.meta.version)
        assertEquals("0.1.30-poc", runBlocking { repo.ensureBook("2Sam") }.meta.version)
        assertEquals("0.1.31-poc", runBlocking { repo.ensureBook("1Kgs") }.meta.version)
        assertEquals("0.1.32-poc", runBlocking { repo.ensureBook("2Kgs") }.meta.version)
        assertEquals("0.1.33-poc", runBlocking { repo.ensureBook("1Chr") }.meta.version)
        assertEquals("0.1.34-poc", runBlocking { repo.ensureBook("2Chr") }.meta.version)
        assertEquals("0.1.35-poc", runBlocking { repo.ensureBook("Ezra") }.meta.version)
        assertEquals("0.1.36-poc", runBlocking { repo.ensureBook("Neh") }.meta.version)
        assertEquals("0.1.37-poc", runBlocking { repo.ensureBook("Tob") }.meta.version)
        assertEquals("0.1.38-poc", runBlocking { repo.ensureBook("Jdt") }.meta.version)
        assertEquals("0.1.39-poc", runBlocking { repo.ensureBook("Esth") }.meta.version)
        assertEquals("0.1.40-poc", runBlocking { repo.ensureBook("Job") }.meta.version)
        assertEquals("0.1.41-poc", runBlocking { repo.ensureBook("Ps") }.meta.version)
        assertEquals("0.1.42-poc", runBlocking { repo.ensureBook("Prov") }.meta.version)
        assertEquals("0.1.43-poc", runBlocking { repo.ensureBook("Eccl") }.meta.version)
        assertEquals("0.1.44-poc", runBlocking { repo.ensureBook("Song") }.meta.version)
        assertEquals("0.1.45-poc", runBlocking { repo.ensureBook("Wis") }.meta.version)
        assertEquals("0.1.46-poc", runBlocking { repo.ensureBook("Sir") }.meta.version)
        assertEquals("0.1.47-poc", runBlocking { repo.ensureBook("Isa") }.meta.version)
        assertEquals("0.1.48-poc", runBlocking { repo.ensureBook("Jer") }.meta.version)
        assertEquals("0.1.49-poc", runBlocking { repo.ensureBook("Lam") }.meta.version)
        assertEquals("0.1.50-poc", runBlocking { repo.ensureBook("Bar") }.meta.version)
        assertEquals("0.1.51-poc", runBlocking { repo.ensureBook("Ezek") }.meta.version)
        assertEquals("0.1.52-poc", runBlocking { repo.ensureBook("Dan") }.meta.version)
        assertEquals("0.1.53-poc", runBlocking { repo.ensureBook("Hos") }.meta.version)
        assertEquals("0.1.54-poc", runBlocking { repo.ensureBook("Joel") }.meta.version)
        assertEquals("0.1.55-poc", runBlocking { repo.ensureBook("Amos") }.meta.version)
        assertEquals("0.1.56-poc", runBlocking { repo.ensureBook("Obad") }.meta.version)
        assertEquals("0.1.57-poc", runBlocking { repo.ensureBook("Jonah") }.meta.version)
        assertEquals("0.1.58-poc", runBlocking { repo.ensureBook("Mic") }.meta.version)
        assertEquals("0.1.59-poc", runBlocking { repo.ensureBook("Nah") }.meta.version)
        assertEquals("0.1.60-poc", runBlocking { repo.ensureBook("Hab") }.meta.version)
        assertEquals("0.1.61-poc", runBlocking { repo.ensureBook("Zeph") }.meta.version)
        assertEquals("0.1.62-poc", runBlocking { repo.ensureBook("Hag") }.meta.version)
        assertEquals("0.1.63-poc", runBlocking { repo.ensureBook("Zech") }.meta.version)
        assertEquals("0.1.64-poc", runBlocking { repo.ensureBook("Mal") }.meta.version)
        assertEquals("0.1.65-poc", runBlocking { repo.ensureBook("1Macc") }.meta.version)
        assertEquals("0.1.66-poc", runBlocking { repo.ensureBook("2Macc") }.meta.version)
        assertEquals("0.1.67-poc", runBlocking { repo.ensureBook("Matt") }.meta.version)
        assertEquals("0.1.67-poc", runBlocking { repo.ensureBook("Mark") }.meta.version)
        assertEquals("0.1.68-poc", runBlocking { repo.ensureBook("Luke") }.meta.version)
        assertEquals("0.1.68-poc", runBlocking { repo.ensureBook("John") }.meta.version)
        assertEquals("0.1.69-poc", runBlocking { repo.ensureBook("Acts") }.meta.version)
        assertEquals("0.1.69-poc", runBlocking { repo.ensureBook("Rom") }.meta.version)
        assertEquals("0.1.70-poc", runBlocking { repo.ensureBook("1Cor") }.meta.version)
        assertEquals("0.1.70-poc", runBlocking { repo.ensureBook("2Cor") }.meta.version)
        assertEquals("0.1.70-poc", runBlocking { repo.ensureBook("Gal") }.meta.version)
        for (book in listOf("Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm")) {
            assertEquals("0.1.71-poc", runBlocking { repo.ensureBook(book) }.meta.version)
        }
        for (book in listOf("Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude")) {
            assertEquals("0.1.72-poc", runBlocking { repo.ensureBook(book) }.meta.version)
        }
        assertEquals(repo.metaVersion, runBlocking { repo.ensureBook("Rev") }.meta.version)
        for (book in listOf("Gen", "Exo", "Lev", "Num")) {
            assertEquals("0.1.24-poc", runBlocking { repo.ensureBook(book) }.meta.version)
        }
    }

    @Test
    fun catalogTotalsMatchTheShippedData() {
        val totals = repo.catalog.totals
        assertEquals(listOf("Gen" to 50, "Exo" to 40, "Lev" to 27, "Num" to 36, "Deut" to 34, "Josh" to 24, "Judg" to 21, "Ruth" to 4, "1Sam" to 31, "2Sam" to 24, "1Kgs" to 22, "2Kgs" to 25, "1Chr" to 29, "2Chr" to 36, "Ezra" to 10, "Neh" to 13, "Tob" to 14, "Jdt" to 16, "Esth" to 16, "Job" to 42, "Ps" to 150, "Prov" to 31, "Eccl" to 12, "Song" to 8, "Wis" to 19, "Sir" to 51, "Isa" to 66, "Jer" to 52, "Lam" to 5, "Bar" to 6, "Ezek" to 48, "Dan" to 14, "Hos" to 14, "Joel" to 3, "Amos" to 9, "Obad" to 1, "Jonah" to 4, "Mic" to 7, "Nah" to 3, "Hab" to 3, "Zeph" to 3, "Hag" to 2, "Zech" to 14, "Mal" to 4, "1Macc" to 16, "2Macc" to 15, "Matt" to 28, "Mark" to 16, "Luke" to 24, "John" to 21, "Acts" to 28, "Rom" to 16, "1Cor" to 16, "2Cor" to 13, "Gal" to 6, "Eph" to 6, "Phil" to 4, "Col" to 4, "1Thess" to 5, "2Thess" to 3, "1Tim" to 6, "2Tim" to 4, "Titus" to 3, "Phlm" to 1, "Heb" to 13, "Jas" to 5, "1Pet" to 5, "2Pet" to 3, "1John" to 5, "2John" to 1, "3John" to 1, "Jude" to 1, "Rev" to 22), repo.bookSummaries.map { it.osis to it.chapters })
        assertEquals(repo.bookSummaries.size, totals.books)
        assertEquals(1530 + 1211 + 858 + 1288 + 959 + 658 + 618 + 85 + 811 + 695 + 817 + 719 + 940 + 822 + 280 + 404 + 298 + 346 + 275 + 1070 + 2527 + 915 + 222 + 116 + 439 + 1592 + 1292 + 1363 + 154 + 213 + 1272 + 531 + 198 + 73 + 147 + 21 + 48 + 104 + 47 + 56 + 53 + 38 + 211 + 55 + 929 + 558 + 1070 + 677 + 1151 + 879 + 1004 + 433 + 437 + 255 + 149 + 155 + 104 + 95 + 89 + 47 + 113 + 83 + 46 + 25 + 303 + 108 + 105 + 61 + 105 + 13 + 14 + 25 + 405, totals.verses)
        assertEquals(totals.verses, repo.bookSummaries.sumOf { it.verses })
        assertEquals(totals.verses, repo.bookSummaries.sumOf { b -> repo.chaptersFor(b.osis).sumOf { it.verseIds.size } })

        val glossIdsUsed = tokens.mapNotNull { it.glossId }.toSet()
        val glossEntries = runBlocking { repo.ensureGlosses() }
        assertEquals(totals.glosses, glossEntries.size)
        assertEquals(glossIdsUsed, glossEntries.keys)

        val stubs = tokens.count { it.glossId!!.startsWith("stub:") }
        val curated = tokens.count { it.glossId!!.startsWith("curated:") }
        assertEquals(totals.glossStubs, stubs)
        assertEquals(0, stubs)
        assertEquals(stubs, runBlocking { repo.ensureBook("Lev") }.verses.flatMap { it.words }.count { it.glossId!!.startsWith("stub:") })
        assertEquals(stubs, runBlocking { repo.ensureBook("Num") }.verses.flatMap { it.words }.count { it.glossId!!.startsWith("stub:") })
        assertEquals(stubs, runBlocking { repo.ensureBook("Deut") }.verses.flatMap { it.words }.count { it.glossId!!.startsWith("stub:") })
        for (book in listOf("Josh", "Judg", "Ruth", "1Sam", "2Sam", "1Kgs", "2Kgs", "1Chr", "2Chr", "Ezra", "Neh", "Tob", "Jdt", "Esth", "Job", "Ps", "Prov", "Eccl", "Song", "Wis", "Sir", "Isa", "Jer", "Lam", "Bar", "Ezek", "Dan", "Hos", "Joel", "Amos", "Obad", "Jonah", "Mic", "Nah", "Hab", "Zeph", "Hag", "Zech", "Mal", "1Macc", "2Macc", "Matt", "Mark", "Luke", "John", "Acts", "Rom", "1Cor", "2Cor", "Gal", "Eph", "Phil", "Col", "1Thess", "2Thess", "1Tim", "2Tim", "Titus", "Phlm", "Heb", "Jas", "1Pet", "2Pet", "1John", "2John", "3John", "Jude", "Rev")) {
            assertEquals(stubs, runBlocking { repo.ensureBook(book) }.verses.flatMap { it.words }.count { it.glossId!!.startsWith("stub:") })
        }
        assertEquals(totals.glossCurated, curated)
        assertEquals(tokens.size, totals.glossHits + totals.glossStubs)
        assertEquals(totals.phoneticPending, tokens.count { it.phoneticPending })
    }

    @Test
    fun noShippedGlossIsAStubOrCarriesTheStubNote() {
        val glosses = runBlocking { repo.ensureGlosses() }.values
        assertEquals(emptyList<String>(), glosses.filter {
            it.id.startsWith("stub:") || it.source == "stub" || it.primary == "[pending review]" ||
                it.note == "Leviticus form awaiting a reviewed gloss."
        }.map { it.id })
    }

    @Test
    fun everyShippedBookHasItsCatalogTitleInBookTitles() {
        val books = repo.catalog.books
        assertEquals(73, books.size)
        assertEquals(books.map { it.title }, books.map { BookTitles.title(it.osis) })
    }

    @Test
    fun aboutLineShowsTheShippedTotals() {
        val totals = repo.catalog.totals
        assertEquals("73 books · 35809 verses · ${totals.glosses} gloss entries", AboutCopy.totalsLine(totals))
    }
}
