package com.latinpoc.learner

import com.latinpoc.learner.data.Gloss
import com.latinpoc.learner.data.PackRepository
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.BeforeClass
import org.junit.Test
import java.io.File
import java.io.FileNotFoundException

class ScribaV0119PackTest {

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
                    it.ensureGlosses()
                }
            }
        }
    }

    private fun token(verseId: String, surface: String) =
        repo.verse(verseId)!!.words.first { it.la == surface }

    private fun gloss(verseId: String, surface: String): Gloss =
        repo.gloss(token(verseId, surface).glossId)!!

    private fun allTokens() = repo.bookSummaries.flatMap { book ->
        repo.chaptersFor(book.osis).flatMap { ch -> ch.verseIds.map { repo.verse(it)!! } }
    }.flatMap { it.words }

    @Test
    fun caeAndOeBeforeCAndG_followTheFrontVowelRule() {
        assertEquals("chelum", token("Gen.1.1", "cælum").phonetic)
        assertEquals("chelum", token("Gen.1.8", "Cælum").phonetic)
        assertEquals("chepit", token("Gen.4.26", "cœpit").phonetic)
        assertEquals("kalije", token("Gen.14.23", "caligæ").phonetic)
    }

    @Test
    fun scAndXcBeforeFrontVowels_areShAndKsh() {
        assertEquals("kreshite", token("Gen.1.22", "Crescite").phonetic)
        assertEquals("pishibus", token("Gen.1.26", "piscibus").phonetic)
        assertEquals("vesheris", token("Gen.3.19", "vesceris").phonetic)
        assertEquals("ekshelsum", token("Gen.14.22", "excelsum").phonetic)
    }

    @Test
    fun noShippedPhoneticStillCarriesTheOldSchSequence() {
        val bad = allTokens().filter { "sch" in it.phonetic }
        assertTrue(bad.joinToString { "${it.la}=${it.phonetic}" }, bad.isEmpty())
    }

    @Test
    fun diaeresisWordsKeepBothVowels() {
        assertEquals("noe", token("Gen.5.29", "Noë").phonetic)
        assertEquals("israel", token("Gen.32.28", "Israël").phonetic)
    }

    @Test
    fun waveA_hardWrongGlossesAreCorrected() {
        assertEquals("Abram (proper name)", gloss("Gen.11.26", "Abram").primary)
        assertEquals("daughter(s)", gloss("Gen.11.29", "filia").primary)
        assertEquals("girl / maiden", gloss("Gen.24.14", "puella").primary)
        assertEquals("ark (chest)", gloss("Gen.6.14", "arca").primary)
        assertEquals("whom / which (m. acc. pl.)", gloss("Gen.7.20", "quos").primary)
        assertEquals("by name / named", gloss("Gen.4.17", "nomine").primary)
        assertEquals("first-born", gloss("Gen.27.19", "primogenitus").primary)
        assertEquals("mistress", gloss("Gen.39.7", "domina").primary)
        assertEquals("chief / leader", gloss("Gen.26.26", "dux").primary)
    }

    @Test
    fun waveA_properNamesAreNamesNotCommonNouns() {
        assertEquals("Ham", gloss("Gen.5.31", "Cham").primary)
        assertEquals("Dinah", gloss("Gen.34.1", "Dina").primary)
        assertEquals("Levi", gloss("Gen.29.34", "Levi").primary)
        assertEquals("proper name", gloss("Gen.5.31", "Cham").definition)
    }

    @Test
    fun waveA_hicAndTribusAreChosenPerVerse() {
        assertEquals("this (one)", gloss("Gen.5.1", "Hic").primary)
        assertEquals("here", gloss("Gen.16.13", "hic").primary)
        assertEquals("three", gloss("Gen.11.13", "tribus").primary)
        assertEquals("tribe(s)", gloss("Gen.27.29", "tribus").primary)
    }

    @Test
    fun waveA_majorAndGenerumAreChosenPerVerse() {
        assertEquals("greater", gloss("Gen.4.13", "Major").primary)
        assertEquals("greater / elder", gloss("Gen.25.23", "major").primary)
        assertEquals("son-in-law", gloss("Gen.19.12", "generum").primary)
    }

    @Test
    fun waveA_verseSpecificOverridesLeaveOtherOccurrencesAlone() {
        assertEquals("greater", gloss("Gen.4.13", "Major").primary)
        assertEquals("curated:generum_son_in_law", token("Gen.19.12", "generum").glossId)
        assertEquals("curated:generum_son_in_law", token("Gen.30.36", "generum").glossId)
    }

    @Test
    fun waveB_noGen1To3TokenIsStillAStub() {
        val stubs = (1..3).flatMap { c -> repo.chaptersFor("Gen").first { it.chapter == c }.verseIds }
            .flatMap { repo.verse(it)!!.words }
            .filter { it.glossId?.startsWith("stub:") == true }
        assertTrue(stubs.joinToString { "${it.la}=${it.glossId}" }, stubs.isEmpty())
    }

    @Test
    fun waveB_stubProposalsAreApplied() {
        assertEquals("let (them) be gathered", gloss("Gen.1.9", "Congregentur").primary)
        assertEquals("sewed (together)", gloss("Gen.3.7", "consuerunt").primary)
        assertEquals("Phison (river; Hebrew Pishon)", gloss("Gen.2.11", "Phison").primary)
    }

    @Test
    fun waveB_probableGlossesCarryScribasTag() {
        for ((verse, surface) in listOf("Gen.1.21" to "motabilem", "Gen.2.9" to "visu", "Gen.3.19" to "vesceris")) {
            val g = gloss(verse, surface)
            assertNotNull(surface, g.note)
            assertTrue("$surface: ${g.note}", g.note!!.startsWith("Probable"))
        }
        assertFalse(gloss("Gen.1.9", "Congregentur").note!!.contains("Probable"))
    }
}
