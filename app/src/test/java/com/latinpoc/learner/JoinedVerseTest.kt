package com.latinpoc.learner

import com.latinpoc.learner.data.DouayCopy
import com.latinpoc.learner.data.EnglishLine
import com.latinpoc.learner.data.PackRepository
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.io.FileNotFoundException

class JoinedVerseTest {
    private val repo = runBlocking {
        PackRepository.loadWithOpener { path ->
            val file = File("src/main/assets", path)
            if (!file.isFile) throw FileNotFoundException(path)
            file.inputStream()
        }.also {
            it.ensureBook("2Sam")
            it.ensureBook("Jdt")
            it.ensureBook("Ps")
            it.ensureBook("Sir")
            it.ensureBook("Isa")
        }
    }

    @Test
    fun verse13_39ShowsTheJoinLineAndVerse13_38CarriesTheSharedEnglishOnce() {
        val host = repo.verse("2Sam.13.38")!!.english
        val joined = repo.verse("2Sam.13.39")!!.english
        assertTrue(host.text.endsWith("because he was comforted concerning the death of Amnon."))
        assertNull(host.joinedWith)
        assertNull(DouayCopy.joinedLine(host))
        assertEquals("", joined.text)
        assertEquals("2Sam.13.38", joined.joinedWith)
        assertEquals("Joined with verse 38: the Douay–Rheims prints this verse's English there.", DouayCopy.joinedLine(joined))
        val chapter = repo.chaptersFor("2Sam").first { it.chapter == 13 }.verseIds
        assertEquals(listOf("2Sam.13.38", "2Sam.13.39"), chapter.takeLast(2))
    }

    @Test
    fun judith4_6ShowsTheJoinLineAndJudith4_5CarriesTheSharedEnglishOnce() {
        val host = repo.verse("Jdt.4.5")!!.english
        val joined = repo.verse("Jdt.4.6")!!.english
        assertTrue(host.text.endsWith("where the way was narrow between the mountains."))
        assertNull(host.joinedWith)
        assertNull(DouayCopy.joinedLine(host))
        assertEquals("", joined.text)
        assertEquals("Jdt.4.5", joined.joinedWith)
        assertEquals("Joined with verse 5: the Douay–Rheims prints this verse's English there.", DouayCopy.joinedLine(joined))
        val chapter = repo.chaptersFor("Jdt").first { it.chapter == 4 }.verseIds
        assertEquals(listOf("Jdt.4.5", "Jdt.4.6"), chapter.subList(4, 6))
    }

    @Test
    fun psalmsJoinedVersesShowTheJoinLineAndHostsCarryTheSharedEnglishOnce() {
        val pairs = listOf(
            Triple(19, 9, "hear us in the day that we shall call upon thee."),
            Triple(28, 10, "bless his people with peace."),
            Triple(150, 5, "let every spirit praise the Lord. Alleluia.")
        )
        for ((chapterNum, hostVerse, suffix) in pairs) {
            val hostId = "Ps.$chapterNum.$hostVerse"
            val joinedId = "Ps.$chapterNum.${hostVerse + 1}"
            val host = repo.verse(hostId)!!.english
            val joined = repo.verse(joinedId)!!.english
            assertTrue(hostId, host.text.endsWith(suffix))
            assertNull(hostId, host.joinedWith)
            assertNull(hostId, DouayCopy.joinedLine(host))
            assertEquals(joinedId, "", joined.text)
            assertEquals(joinedId, hostId, joined.joinedWith)
            assertEquals(
                joinedId,
                "Joined with verse $hostVerse: the Douay–Rheims prints this verse's English there.",
                DouayCopy.joinedLine(joined)
            )
            val chapter = repo.chaptersFor("Ps").first { it.chapter == chapterNum }.verseIds
            assertEquals(listOf(hostId, joinedId), chapter.takeLast(2))
        }
    }

    @Test
    fun sirach29_17ShowsTheJoinLineAndSirach29_16CarriesTheSharedEnglishOnce() {
        val host = repo.verse("Sir.29.16")!!.english
        val joined = repo.verse("Sir.29.17")!!.english
        assertTrue(host.text.endsWith("and better than the spear:"))
        assertNull(host.joinedWith)
        assertNull(DouayCopy.joinedLine(host))
        assertEquals("", joined.text)
        assertEquals("Sir.29.16", joined.joinedWith)
        assertEquals("Joined with verse 16: the Douay–Rheims prints this verse's English there.", DouayCopy.joinedLine(joined))
        val chapter = repo.chaptersFor("Sir").first { it.chapter == 29 }.verseIds
        assertEquals(listOf("Sir.29.16", "Sir.29.17"), chapter.subList(15, 17))
    }

    @Test
    fun isaiah46_12ShowsTheJoinLineAndIsaiah45_23MergesDrbo23And24() {
        val host = repo.verse("Isa.46.11")!!.english
        val joined = repo.verse("Isa.46.12")!!.english
        assertTrue(host.text.endsWith("Hear me, O ye hardhearted, who are far from justice."))
        assertNull(host.joinedWith)
        assertNull(DouayCopy.joinedLine(host))
        assertEquals("", joined.text)
        assertEquals("Isa.46.11", joined.joinedWith)
        assertEquals("Joined with verse 11: the Douay–Rheims prints this verse's English there.", DouayCopy.joinedLine(joined))
        val chapter46 = repo.chaptersFor("Isa").first { it.chapter == 46 }.verseIds
        assertEquals(listOf("Isa.46.11", "Isa.46.12"), chapter46.subList(10, 12))

        val merged = repo.verse("Isa.45.23")!!.english
        assertTrue(merged.text.startsWith("I have sworn by myself,"))
        assertTrue(merged.text.endsWith("and every tongue shall swear."))
        assertNull(merged.joinedWith)
        assertEquals(140, repo.catalog.totals.englishGaps)
    }

    @Test
    fun aVerseWithoutTheFieldStillParses() {
        assertNull(EnglishLine(text = "x").joinedWith)
        assertEquals(1, repo.chaptersFor("2Sam").flatMap { it.verseIds }.count { repo.verse(it)!!.english.joinedWith != null })
        assertEquals(1, repo.chaptersFor("Jdt").flatMap { it.verseIds }.count { repo.verse(it)!!.english.joinedWith != null })
        assertEquals(3, repo.chaptersFor("Ps").flatMap { it.verseIds }.count { repo.verse(it)!!.english.joinedWith != null })
        assertEquals(1, repo.chaptersFor("Sir").flatMap { it.verseIds }.count { repo.verse(it)!!.english.joinedWith != null })
        assertEquals(1, repo.chaptersFor("Isa").flatMap { it.verseIds }.count { repo.verse(it)!!.english.joinedWith != null })
    }
}
