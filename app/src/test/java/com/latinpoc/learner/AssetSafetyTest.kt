package com.latinpoc.learner

import com.latinpoc.learner.TestPacks.fakeAssets
import com.latinpoc.learner.TestPacks.gzip
import com.latinpoc.learner.data.AssetTooLargeException
import com.latinpoc.learner.data.PackRepository
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.util.zip.GZIPOutputStream

class AssetSafetyTest {

    private val unsafePaths = listOf(
        "../outside.json",
        "data/../../outside.json",
        "data/books/../../../outside.json",
        "/data/books/Gen.json",
        "/etc/passwd",
        "data\\books\\Gen.json",
        "..\\outside.json"
    )

    private fun catalogWith(field: String, value: String): String {
        val escaped = value.replace("\\", "\\\\")
        val marker = Regex("\"$field\": \"[^\"]*\"")
        require(marker.containsMatchIn(TestPacks.catalogJson))
        return TestPacks.catalogJson.replace(marker, Regex.escapeReplacement("\"$field\": \"$escaped\""))
    }

    private fun repoFor(catalog: String) = runBlocking {
        val assets = fakeAssets("data/catalog.json" to catalog.toByteArray())
        assets to PackRepository.loadWithOpener(assets.opener)
    }

    @Test
    fun assetCandidates_rejectsEveryUnsafeForm() {
        for (path in unsafePaths) {
            val e = assertThrows(path, IllegalArgumentException::class.java) {
                PackRepository.assetCandidates("data/books/Gen.json", path)
            }
            assertTrue(e.message, e.message!!.contains("Unsafe asset path"))
        }
    }

    @Test
    fun assetCandidates_acceptsDotsInsideNames() {
        assertEquals(
            listOf("data/books/Gen..v2.json", "data/a.b/c.json"),
            PackRepository.assetCandidates("books/Gen..v2.json", "data/a.b/c.json")
        )
    }

    @Test
    fun ensureBook_unsafeCatalogPath_failsWithoutOpeningAnyBookAsset() {
        for (field in listOf("asset", "assetGz")) {
            for (path in unsafePaths) {
                val (assets, repo) = repoFor(catalogWith(field, path))
                val opensBefore = assets.opens.size

                assertThrows("$field=$path", IllegalArgumentException::class.java) {
                    runBlocking { repo.ensureBook("Gen") }
                }
                assertEquals("$field=$path", opensBefore, assets.opens.size)
                assertFalse(repo.isBookLoaded("Gen"))
            }
        }
    }

    @Test
    fun load_unsafeGlossPath_failsAtCatalogLoad() {
        for (field in listOf("glossesAsset", "glossesAssetGz")) {
            val assets = fakeAssets("data/catalog.json" to catalogWith(field, "../x.json").toByteArray())

            val e = assertThrows(field, IllegalArgumentException::class.java) {
                runBlocking { PackRepository.loadWithOpener(assets.opener) }
            }
            assertTrue(e.message, e.message!!.contains("Unsafe asset path"))
        }
    }

    private fun gzipOfZeros(size: Long): ByteArray {
        val out = ByteArrayOutputStream()
        GZIPOutputStream(out).use { gz ->
            val chunk = ByteArray(1 shl 16)
            var left = size
            while (left > 0) {
                val n = minOf(left, chunk.size.toLong()).toInt()
                gz.write(chunk, 0, n)
                left -= n
            }
        }
        return out.toByteArray()
    }

    @Test
    fun decodePossiblyGzipped_capIsInclusive_plainAndGzip() {
        val body = "x".repeat(100)
        assertEquals(body, PackRepository.decodePossiblyGzipped(ByteArrayInputStream(body.toByteArray()), 100))
        assertEquals(body, PackRepository.decodePossiblyGzipped(ByteArrayInputStream(gzip(body)), 100))

        assertThrows(AssetTooLargeException::class.java) {
            PackRepository.decodePossiblyGzipped(ByteArrayInputStream(body.toByteArray()), 99)
        }
        assertThrows(AssetTooLargeException::class.java) {
            PackRepository.decodePossiblyGzipped(ByteArrayInputStream(gzip(body)), 99)
        }
    }

    @Test
    fun ensureBook_gzipBombOverTheCap_failsClearly_andDoesNotFallBackToPlain() = runBlocking {
        val bomb = gzipOfZeros(PackRepository.MAX_ASSET_BYTES.toLong() + 1)
        assertTrue("fixture must be a small compressed file", bomb.size < 1_000_000)
        val assets = fakeAssets("data/books/Gen.json.gz" to bomb)
        val repo = PackRepository.loadWithOpener(assets.opener)

        val e = assertThrows(AssetTooLargeException::class.java) {
            runBlocking { repo.ensureBook("Gen") }
        }

        assertTrue(e.message, e.message!!.contains("data/books/Gen.json.gz"))
        assertTrue(e.message, e.message!!.contains("${PackRepository.MAX_ASSET_BYTES}-byte limit"))
        assertFalse("data/books/Gen.json" in assets.opens)
        assertFalse(repo.isBookLoaded("Gen"))
    }

    @Test
    fun ensureGlosses_gzipBombOverTheCap_failsAndStaysNotReady() = runBlocking {
        val assets = fakeAssets("data/glosses.json.gz" to gzipOfZeros(PackRepository.MAX_ASSET_BYTES.toLong() + 1))
        val repo = PackRepository.loadWithOpener(assets.opener)

        assertThrows(AssetTooLargeException::class.java) { runBlocking { repo.ensureGlosses() } }

        assertFalse(repo.glossesReady)
    }
}
