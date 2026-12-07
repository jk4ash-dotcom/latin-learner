package com.latinpoc.learner

import com.latinpoc.learner.data.PackRepository
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import java.io.FileNotFoundException
import java.util.zip.GZIPInputStream

class ShippedPackLoadTest {

    private val shippedAssets = File("src/main/assets")

    private fun shippedRepo(): PackRepository = runBlocking {
        PackRepository.loadWithOpener { path ->
            val file = File(shippedAssets, path)
            if (!file.isFile) throw FileNotFoundException(path)
            file.inputStream()
        }
    }

    @Test
    fun shippedGlosses_loadFromGzipOnlyAssets() = runBlocking {
        assertTrue(File(shippedAssets, "data/glosses.json.gz").isFile)
        assertFalse(File(shippedAssets, "data/glosses.json").exists())

        val repo = shippedRepo()
        repo.ensureGlosses()

        assertTrue(repo.glossesReady)
        val firstGlossId = repo.ensureBook("Gen").let { repo.verse("Gen.1.1")!!.words.first().glossId }
        assertNotNull(repo.gloss(firstGlossId))
    }

    @Test
    fun shippedGenesis_loadsFromGzipOnlyAssets() = runBlocking {
        assertFalse(File(shippedAssets, "data/books/Gen.json").exists())

        val repo = shippedRepo()
        repo.ensureBook("Gen")

        assertNotNull(repo.verse("Gen.1.1"))
        assertTrue(repo.versesInChapter("Gen", 1).isNotEmpty())
    }

    @Test
    fun decodePossiblyGzipped_matchesPlainGunzipOfEveryShippedAsset() {
        val gzFiles = shippedAssets.walkTopDown().filter { it.isFile && it.name.endsWith(".gz") }.toList()
        assertTrue(gzFiles.isNotEmpty())
        for (file in gzFiles) {
            val expected = GZIPInputStream(file.inputStream()).use { it.readBytes() }.toString(Charsets.UTF_8)

            val actual = file.inputStream().use { PackRepository.decodePossiblyGzipped(it) }

            assertEquals(file.name, expected, actual)
        }
    }
}
