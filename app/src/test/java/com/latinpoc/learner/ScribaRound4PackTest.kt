package com.latinpoc.learner

import com.latinpoc.learner.data.PackRepository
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
import java.util.zip.GZIPInputStream

class ScribaRound4PackTest {

    companion object {
        private val assets = File("src/main/assets")
        private lateinit var repo: PackRepository
        private lateinit var finalStubs: List<JsonObject>

        @JvmStatic
        @BeforeClass
        fun loadShippedPack() {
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
            finalStubs = Json.parseToJsonElement(File("../tools/pipeline/data/scriba_round4_final_stubs_v0119.json").readText())
                .jsonArray.map { it.jsonObject }
        }

        private val DEV_MARKER =
            Regex("""\b(?:NEVER|NOT|Unshippable|Fill stub|Prefer|DICTLINE|POS-preferred|Kill|override|SHIP_BLOCK|Wave ?\d+|v0\.1\.\d+)\b""")
    }

    private fun JsonObject.text(field: String) = getValue(field).jsonPrimitive.content

    private val tokens
        get() = repo.chaptersFor("Gen").flatMap { it.verseIds }.flatMap { id -> repo.verse(id)!!.words.map { id to it } }

    @Test
    fun noStubIsLeftAnywhereInTheBook() {
        assertEquals(0, tokens.count { (_, t) -> t.glossId?.startsWith("stub:") != false })
        assertEquals(0, repo.catalog.totals.glossStubs)
        val entries = runBlocking { repo.ensureGlosses() }
        assertTrue(entries.keys.none { it.startsWith("stub:") })
        assertEquals(0, entries.values.count { it.source == "stub" || it.primary.startsWith("[pending") })
    }

    @Test
    fun everyFinalStubRowIsAppliedAtItsRef() {
        assertEquals(1232, finalStubs.size)
        for (row in finalStubs) {
            val ref = "Gen.${row.text("allRefs")}"
            val surface = row.text("surface").lowercase()
            val hit = repo.verse(ref)!!.words.single { it.la.lowercase() == surface }
            val gloss = repo.gloss(hit.glossId)!!
            assertEquals(ref + " " + surface, row.text("proposedPrimary"), gloss.primary)
            assertEquals(ref + " " + surface, row.text("confidence") == "probable", gloss.note!!.startsWith("Probable"))
        }
    }

    @Test
    fun accingeturIsTheOnlyProbableInTheFinalBatch() {
        assertEquals(listOf("stub:accingetur"), finalStubs.filter { it.text("confidence") == "probable" }.map { it.text("glossKey") })
    }

    @Test
    fun lookAlikeNotesAreHonoured() {
        val expected = mapOf(
            "Gen.18.13" to ("anus" to "old woman"),
            "Gen.21.16" to ("jacere" to "to throw (cast)"),
            "Gen.45.9" to ("moreris" to "delay (do not delay)"),
            "Gen.41.26" to ("vim" to "meaning (force)"),
            "Gen.14.23" to ("corigiam" to "shoe-latchet (thong)")
        )
        for ((ref, pair) in expected) {
            val (surface, primary) = pair
            val t = repo.verse(ref)!!.words.single { it.la.lowercase() == surface }
            assertEquals(ref, primary, repo.gloss(t.glossId)!!.primary)
        }
    }

    @Test
    fun s1_duxitUxoresIsTookAsWives() {
        val t = repo.verse("Gen.26.34")!!.words.single { it.la.lowercase() == "duxit" }
        assertEquals("took (as wives)", repo.gloss(t.glossId)!!.primary)
        val one = repo.verse("Gen.25.1")!!.words.single { it.la.lowercase() == "duxit" }
        assertEquals("took (a wife)", repo.gloss(one.glossId)!!.primary)
    }

    @Test
    fun s2_noNoteOrSourceCitesAReviewVersion() {
        val offenders = runBlocking { repo.ensureGlosses() }.values
            .filter { g -> listOfNotNull(g.note, g.source).any { Regex("""v0\.1\.\d+""").containsMatchIn(it) } }
        assertTrue(offenders.take(3).joinToString { it.id }, offenders.isEmpty())
        assertEquals("Corrected per review; Gloss ≠ verse translation.", repo.gloss("curated:tenebo")!!.note)
        assertTrue(repo.gloss("curated:pascit")!!.note!!.startsWith("Corrected per review;"))
    }

    @Test
    fun noUserVisibleNoteCarriesDeveloperText() {
        val offenders = runBlocking { repo.ensureGlosses() }.values
            .filter { g -> g.note?.let { DEV_MARKER.containsMatchIn(it) } == true }
        assertTrue(offenders.take(3).joinToString { "${it.id}: ${it.note}" }, offenders.isEmpty())
    }

    @Test
    fun noShippedAssetNamesTheReviewer() {
        val files = assets.walkTopDown().filter { it.isFile }.toList()
        assertTrue(files.isNotEmpty())
        for (file in files) {
            val bytes = if (file.name.endsWith(".gz")) GZIPInputStream(file.inputStream()).use { it.readBytes() } else file.readBytes()
            assertFalse(file.path, bytes.toString(Charsets.UTF_8).contains("Scriba"))
        }
    }
}
