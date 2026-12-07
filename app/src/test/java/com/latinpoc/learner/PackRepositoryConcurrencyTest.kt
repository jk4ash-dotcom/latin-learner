package com.latinpoc.learner

import com.latinpoc.learner.TestPacks.bookJson
import com.latinpoc.learner.TestPacks.catalogJson
import com.latinpoc.learner.TestPacks.glossesJson
import com.latinpoc.learner.data.PackRepository
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.ByteArrayInputStream
import java.io.FileNotFoundException
import java.util.concurrent.atomic.AtomicInteger
import java.util.concurrent.atomic.AtomicReference
import kotlin.concurrent.thread

class PackRepositoryConcurrencyTest {

    private val bookCount = 4000

    private fun osis(i: Int) = "B$i"

    private fun manyBookAssets(): (String) -> java.io.InputStream {
        val books = (0 until bookCount).joinToString(",") {
            """{"osis":"${osis(it)}","title":"T$it","chapters":1,"verses":2,"asset":"data/books/${osis(it)}.json"}"""
        }
        val catalog = catalogJson.replace(
            Regex("\"books\": \\[.*?\\n  \\],", RegexOption.DOT_MATCHES_ALL),
            "\"books\": [$books],"
        )
        return { path ->
            val bytes = when {
                path == "data/catalog.json" -> catalog.toByteArray()
                path == "data/glosses.json" -> glossesJson.toByteArray()
                path.startsWith("data/books/") && path.endsWith(".json") ->
                    bookJson.replace("Gen", path.removePrefix("data/books/").removeSuffix(".json")).toByteArray()
                else -> throw FileNotFoundException(path)
            }
            ByteArrayInputStream(bytes)
        }
    }

    @Test
    fun concurrentReaders_neverLoseALoadedBook_whileMoreBooksAreLoading() = runBlocking {
        val repo = PackRepository.loadWithOpener(manyBookAssets())
        val published = AtomicInteger(0)
        val violation = AtomicReference<String?>(null)
        val readers = List(3) {
            thread(start = true) {
                while (published.get() < bookCount && violation.get() == null) {
                    val done = published.get()
                    for (i in 0 until done) {
                        val b = osis(i)
                        if (!repo.isBookLoaded(b) ||
                            repo.verse("$b.1.1") == null ||
                            repo.chaptersFor(b).isEmpty() ||
                            repo.versesInChapter(b, 1).size != 2
                        ) {
                            violation.compareAndSet(null, "book $b vanished after $done were published")
                            return@thread
                        }
                    }
                }
            }
        }

        for (i in 0 until bookCount) {
            repo.ensureBook(osis(i))
            published.set(i + 1)
        }
        readers.forEach { it.join() }

        assertEquals(null, violation.get())
        assertTrue(repo.isBookLoaded(osis(bookCount - 1)))
    }
}
