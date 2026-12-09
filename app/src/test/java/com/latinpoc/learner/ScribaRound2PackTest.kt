package com.latinpoc.learner

import com.latinpoc.learner.data.Gloss
import com.latinpoc.learner.data.PackRepository
import com.latinpoc.learner.data.Token
import kotlinx.coroutines.runBlocking
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonObject
import kotlinx.serialization.json.jsonArray
import kotlinx.serialization.json.jsonObject
import kotlinx.serialization.json.jsonPrimitive
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.BeforeClass
import org.junit.Test
import java.io.File
import java.io.FileNotFoundException

class ScribaRound2PackTest {

    companion object {
        private lateinit var repo: PackRepository
        private lateinit var nextBatch: List<JsonObject>
        private lateinit var waveC: List<JsonObject>

        private fun rows(name: String): List<JsonObject> =
            Json.parseToJsonElement(File("../tools/pipeline/data/$name").readText()).jsonArray.map { it.jsonObject }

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
            nextBatch = rows("scriba_round2_next_batch_v0119.json")
            waveC = rows("scriba_round2_waveC_v0119.json")
        }

        private val PER_VERSE = mapOf(
            "valet" to mapOf("23.15" to "is worth", "29.6" to "is well", "31.29" to "is able (has power)"),
            "duxit" to mapOf(
                "25.1" to "took (a wife)", "25.20" to "took (a wife)", "26.34" to "took (as wives)",
                "28.9" to "took (a wife)", "29.28" to "took (a wife)", "29.13" to "led (him into his house)"
            ),
            "direxerunt" to mapOf("14.8" to "drew up (battle line)", "18.16" to "directed (eyes)"),
            "recesserunt" to mapOf("14.4" to "withdrew (revolted)", "37.17" to "departed"),
            "veniat" to mapOf("49.6" to "(let / may it) come"),
            "veniret" to mapOf("41.50" to "(before / until it) came / should come", "49.26" to "(before / until it) came / should come")
        )
    }

    private fun tokens(verseId: String, surface: String): List<Token> =
        repo.verse(verseId)!!.words.filter { it.la.lowercase() == surface.lowercase() }

    private fun gloss(verseId: String, surface: String): Gloss =
        repo.gloss(tokens(verseId, surface).single().glossId)!!

    private fun allTokens() = repo.chaptersFor("Gen").flatMap { it.verseIds }
        .map { repo.verse(it)!! }
        .flatMap { v -> v.words.map { v.id to it } }

    private fun JsonObject.text(field: String) = getValue(field).jsonPrimitive.content

    @Test
    fun a1_scitFamilyShowsTheDecidedRespelling() {
        assertEquals("sheet", tokens("Gen.3.5", "Scit").single().phonetic)
        assertEquals("shee-to", tokens("Gen.15.13", "Scito").single().phonetic)
        assertEquals("shee-to", tokens("Gen.20.7", "scito").single().phonetic)
        assertEquals("shee-tis", tokens("Gen.44.27", "scitis").single().phonetic)
        assertEquals("pa-sheet", tokens("Gen.48.15", "pascit").single().phonetic)
        assertEquals("feeds (shepherds)", gloss("Gen.48.15", "pascit").primary)
    }

    @Test
    fun a1_otherScRespellingsAreLeftAlone() {
        assertEquals("kreshite", tokens("Gen.1.22", "Crescite").single().phonetic)
        assertEquals("nashitur", tokens("Gen.2.11", "nascitur").single().phonetic)
    }

    @Test
    fun a2_everyMajorTokenOfTheAncestorsKeyReadsGreaterElder() {
        val refs = listOf(
            "Gen.10.21" to "majore", "Gen.19.33" to "major", "Gen.19.34" to "major", "Gen.19.37" to "major",
            "Gen.27.1" to "majorem", "Gen.27.23" to "majoris", "Gen.29.16" to "majoris", "Gen.37.5" to "majoris",
            "Gen.44.12" to "majore", "Gen.50.7" to "majores"
        )
        for ((v, s) in refs) assertEquals("$v $s", "greater / elder", gloss(v, s).primary)
        assertEquals("greater", gloss("Gen.4.13", "Major").primary)
        assertFalse(allTokens().any { (_, t) -> repo.gloss(t.glossId)?.primary == "ancestors (pl.)" })
    }

    @Test
    fun a3_dicturiAndDicturusAreAboutToSay() {
        assertEquals("about to say (will say)", gloss("Gen.12.12", "dicturi").primary)
        assertEquals("about to say (would say)", gloss("Gen.43.7", "dicturus").primary)
    }

    @Test
    fun a4_generumIsSonInLawAtBothPlaces() {
        assertEquals("son-in-law", gloss("Gen.30.36", "generum").primary)
        assertEquals("son-in-law", gloss("Gen.19.12", "generum").primary)
    }

    @Test
    fun a5_all29NamesCarryScribasText() {
        val names = nextBatch.filter { it.text("section") == "andy_left_out" && "proper name" in it.text("proposedPrimary") }
        assertEquals(29, names.size)
        for (row in names) {
            val surface = row.text("surface").lowercase()
            val hits = allTokens().filter { (_, t) -> t.la.lowercase() == surface }
            assertTrue(surface, hits.isNotEmpty())
            for ((v, t) in hits) {
                val g = repo.gloss(t.glossId)!!
                assertEquals("$v $surface", row.text("proposedPrimary"), g.primary)
                assertEquals("proper name", g.definition)
            }
        }
    }

    @Test
    fun a5_dumaIsANameButDumStaysWhile() {
        assertEquals("Duma (proper name: Dumah)", gloss("Gen.25.14", "Duma").primary)
        assertEquals("curated:duma", tokens("Gen.25.14", "Duma").single().glossId)
        assertEquals("while, as long as, until", repo.gloss("w:dum")!!.primary)
        assertTrue(allTokens().any { (_, t) -> t.glossId == "w:dum" })
    }

    @Test
    fun a6_formsThatNeededTheirOwnGloss() {
        val expected = listOf(
            Triple("Gen.49.30", "emit", "bought"),
            Triple("Gen.42.19", "emistis", "you bought"),
            Triple("Gen.43.4", "ememus", "we will buy"),
            Triple("Gen.41.38", "poterimus", "we will be able / can we"),
            Triple("Gen.44.16", "poterimus", "we will be able / can we"),
            Triple("Gen.13.16", "poterit", "will be able"),
            Triple("Gen.24.47", "suspendi", "I put (on)"),
            Triple("Gen.40.22", "suspendit", "hanged"),
            Triple("Gen.49.11", "pullum", "colt"),
            Triple("Gen.32.15", "pullis", "foals"),
            Triple("Gen.32.15", "pullos", "foals"),
            Triple("Gen.39.15", "tenebam", "I was holding"),
            Triple("Gen.39.18", "tenebam", "I was holding"),
            Triple("Gen.40.11", "tenebam", "I was holding"),
            Triple("Gen.13.9", "tenebo", "I will keep to"),
            Triple("Gen.8.12", "alios", "others"),
            Triple("Gen.26.18", "alios", "others"),
            Triple("Gen.25.1", "aliam", "another"),
            Triple("Gen.27.12", "putet", "(lest) he think")
        )
        for ((v, s, primary) in expected) assertEquals("$v $s", primary, gloss(v, s).primary)
        assertEquals(listOf("we will be able", "can we"), gloss("Gen.41.38", "poterimus").senses)
    }

    @Test
    fun a8_sataKeepsMeasuresAndShowsTheSeahNote() {
        val g = gloss("Gen.18.6", "sata")
        assertEquals("measures", g.primary)
        assertTrue(g.note!!, g.note!!.startsWith("(satum = seah)"))
    }

    @Test
    fun nextBatchAndWaveC_everyRowIsAppliedAtEveryRef() {
        val batch = nextBatch.filter { it.text("section") == "waveB_queue" }
        assertEquals(554, batch.size)
        assertEquals(366, waveC.size)
        var checked = 0
        for (row in batch + waveC) {
            val key = row.text("glossKey").removePrefix("stub:")
            val surfaces = row.text("surface").split("|").map { it.lowercase() }.toSet()
            for (ref in row.text("allRefs").split(" ").distinct()) {
                val verse = "Gen.$ref"
                val hits = repo.verse(verse)!!.words.filter { it.la.lowercase() in surfaces }
                assertTrue("$key $verse", hits.isNotEmpty())
                val want = PER_VERSE[key]?.get(ref) ?: row.text("proposedPrimary")
                for (t in hits) {
                    assertEquals("$key $verse", want, repo.gloss(t.glossId)!!.primary)
                    assertFalse("$key $verse", t.glossId!!.startsWith("stub:"))
                    checked++
                }
            }
        }
        assertEquals(1655 + 366, checked)
    }

    @Test
    fun nextBatchAndWaveC_probableIsMarkedWhereverScribaTagsIt() {
        val probable = (nextBatch.filter { it.text("section") == "waveB_queue" } + waveC)
            .filter { it.text("confidence") == "probable" }
        assertEquals(setOf("stub:quaeque", "stub:dissimulante"), probable.map { it.text("glossKey") }.toSet())
        for (row in probable) {
            val ref = row.text("allRefs").split(" ").first()
            val g = gloss("Gen.$ref", row.text("surface").split("|").first())
            assertTrue(g.note!!, g.note!!.startsWith("Probable"))
        }
        val marked = allTokens().mapNotNull { (_, t) -> repo.gloss(t.glossId) }.filter { it.note?.startsWith("Probable") == true }
        assertEquals(setOf(
                "curated:motabilem", "curated:visu", "curated:quaeque",
                "curated:dissimulante", "curated:accingetur",
                "curated:consequens", "curated:consequenter", "curated:organo",
                "curated:numquid", "curated:supra", "curated:venit"
            ),
            marked.map { it.id }.toSet())
    }

    @Test
    fun noUserVisibleGlossTextMentionsTheReviewer() {
        val offenders = allTokens().mapNotNull { (_, t) -> repo.gloss(t.glossId) }
            .filter { g -> listOfNotNull(g.primary, g.note, g.source, g.definition).any { "Scriba" in it } }
        assertTrue(offenders.take(3).joinToString { it.id }, offenders.isEmpty())
        assertTrue(allTokens().none { (_, t) -> "Scriba" in t.phonetic })
    }
}
