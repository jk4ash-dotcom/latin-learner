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
    fun aVerseWithoutTheFieldStillParses() {
        assertNull(EnglishLine(text = "x").joinedWith)
        assertEquals(1, repo.chaptersFor("2Sam").flatMap { it.verseIds }.count { repo.verse(it)!!.english.joinedWith != null })
        assertEquals(1, repo.chaptersFor("Jdt").flatMap { it.verseIds }.count { repo.verse(it)!!.english.joinedWith != null })
    }
}
