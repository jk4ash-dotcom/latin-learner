package com.latinpoc.learner.data

import android.content.Context
import kotlinx.coroutines.CoroutineDispatcher
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import kotlinx.serialization.json.Json
import java.io.ByteArrayOutputStream
import java.io.FileNotFoundException
import java.io.IOException
import java.io.InputStream
import java.io.PushbackInputStream
import java.util.zip.GZIPInputStream

/**
 * Offline catalog + per-book lazy packs (gzip assets) + shared gloss catalog.
 * Loads off the main thread. aapt2 may strip `.gz` — [readAssetText] handles both.
 */
class PackRepository private constructor(
    val catalog: Catalog,
    @Volatile private var glosses: Map<String, Gloss>?,
    initialBooks: Map<String, LoadedBook>,
    private val assetOpener: (String) -> InputStream,
    private val glossCandidates: List<String>,
    private val io: CoroutineDispatcher
) {
    val metaVersion: String get() = catalog.version
    val scope: String get() = catalog.scope
    val bookSummaries: List<CatalogBook> get() = catalog.books

    val glossesReady: Boolean get() = glosses != null

    @Volatile
    private var books: Map<String, LoadedBook> = initialBooks

    fun chaptersFor(book: String): List<ChapterIndex> =
        books[book]?.pack?.chapters ?: emptyList()

    fun verse(id: String): Verse? = books[id.substringBefore('.')]?.index?.byId?.get(id)

    fun gloss(id: String?): Gloss? {
        val key = id ?: return null
        return glosses?.get(key)
    }

    fun versesInChapter(book: String, chapter: Int): List<Verse> =
        books[book]?.index?.byChapter?.get(chapter) ?: emptyList()

    fun isBookLoaded(book: String): Boolean = books.containsKey(book)

    suspend fun ensureGlosses(): Map<String, Gloss> = withContext(io) {
        glosses?.let { return@withContext it }
        glossMutex.withLock {
            glosses?.let { return@withLock it }
            val text = readAssetText(assetOpener, *glossCandidates.toTypedArray())
            val loaded: Map<String, Gloss> = json.decodeFromString(text)
            glosses = loaded
            loaded
        }
    }

    suspend fun ensureBook(book: String): Pack = withContext(io) {
        books[book]?.let { return@withContext it.pack }
        bookMutex.withLock {
            books[book]?.let { return@withLock it.pack }
            val summary = catalog.books.find { it.osis == book }
                ?: error("Unknown book $book")
            val candidates = assetCandidates(summary.assetGz, summary.asset)
            val text = readAssetText(assetOpener, *candidates.toTypedArray())
            val pack = json.decodeFromString(Pack.serializer(), text)
            books = books + (book to LoadedBook(pack, BookIndex.from(pack)))
            pack
        }
    }

    private val bookMutex = Mutex()
    private val glossMutex = Mutex()

    private class LoadedBook(val pack: Pack, val index: BookIndex)

    private data class BookIndex(
        val byId: Map<String, Verse>,
        val byChapter: Map<Int, List<Verse>>
    ) {
        companion object {
            fun from(pack: Pack): BookIndex {
                val byId = HashMap<String, Verse>(pack.verses.size)
                val byChapter = HashMap<Int, MutableList<Verse>>()
                for (v in pack.verses) {
                    byId[v.id] = v
                    byChapter.getOrPut(v.chapter) { mutableListOf() }.add(v)
                }
                val ordered = HashMap<Int, List<Verse>>(byChapter.size)
                for (ch in pack.chapters) {
                    val list = ch.verseIds.mapNotNull { byId[it] }
                    if (list.isNotEmpty()) ordered[ch.chapter] = list
                }
                for ((ch, list) in byChapter) {
                    ordered.putIfAbsent(ch, list)
                }
                return BookIndex(byId, ordered)
            }
        }
    }

    companion object {
        private const val CATALOG = "data/catalog.json"
        private const val GLOSSES_GZ = "data/glosses.json.gz"
        private const val GLOSSES_PLAIN = "data/glosses.json"

        const val MAX_ASSET_BYTES = 32 * 1024 * 1024

        @Volatile
        private var instance: PackRepository? = null

        private val json = Json {
            ignoreUnknownKeys = true
            isLenient = true
        }

        fun normalizeAssetPath(path: String): String {
            val trimmed = path.trim().removePrefix("/")
            return if (trimmed.startsWith("data/")) trimmed else "data/$trimmed"
        }

        fun assetCandidates(vararg paths: String?): List<String> =
            paths.filterNotNull()
                .map { it.trim() }
                .filter { it.isNotEmpty() }
                .onEach(::requireSafeAssetPath)
                .map { normalizeAssetPath(it) }
                .distinct()

        private fun requireSafeAssetPath(path: String) {
            val unsafe = path.startsWith("/") || '\\' in path || path.split('/').any { it == ".." }
            require(!unsafe) { "Unsafe asset path in catalog: $path" }
        }

        fun readAssetText(opener: (String) -> InputStream, vararg candidates: String): String {
            require(candidates.isNotEmpty()) { "No asset candidates" }
            var last: Exception? = null
            for (path in candidates) {
                try {
                    opener(path).use { raw ->
                        return decodePossiblyGzipped(raw)
                    }
                } catch (e: AssetTooLargeException) {
                    throw AssetTooLargeException(e.maxBytes, path)
                } catch (e: FileNotFoundException) {
                    last = e
                } catch (e: IOException) {
                    last = e
                }
            }
            throw IOException(
                "Missing asset (tried: ${candidates.joinToString()})",
                last
            )
        }

        fun decodePossiblyGzipped(raw: InputStream, maxBytes: Int = MAX_ASSET_BYTES): String {
            val pushback = PushbackInputStream(raw, 2)
            val header = ByteArray(2)
            val n = pushback.read(header)
            if (n > 0) {
                pushback.unread(header, 0, n)
            }
            val stream: InputStream =
                if (n == 2 && header[0] == 0x1f.toByte() && header[1] == 0x8b.toByte()) {
                    GZIPInputStream(pushback)
                } else {
                    pushback
                }
            return String(readCapped(stream, maxBytes), Charsets.UTF_8)
        }

        private fun readCapped(stream: InputStream, maxBytes: Int): ByteArray {
            val out = ByteArrayOutputStream()
            val buf = ByteArray(8192)
            while (true) {
                val n = stream.read(buf)
                if (n < 0) break
                if (out.size() + n > maxBytes) throw AssetTooLargeException(maxBytes)
                out.write(buf, 0, n)
            }
            return out.toByteArray()
        }

        fun parseCombined(text: String): PackRepository {
            val pack = json.decodeFromString(Pack.serializer(), text)
            val catalog = Catalog(
                name = pack.meta.name,
                version = pack.meta.version,
                scope = pack.meta.scope,
                books = pack.chapters
                    .map { it.book }
                    .distinct()
                    .map { osis ->
                        val chs = pack.chapters.filter { it.book == osis }
                        CatalogBook(
                            osis = osis,
                            title = BookTitles.title(osis),
                            chapters = chs.size,
                            verses = pack.verses.count { it.book == osis }
                        )
                    },
                totals = CatalogTotals(
                    books = pack.chapters.map { it.book }.distinct().size,
                    verses = pack.verses.size,
                    glosses = pack.glosses.size
                )
            )
            val byBook = pack.verses.groupBy { it.book }.mapValues { (book, verses) ->
                val bookPack = Pack(
                    meta = pack.meta.copy(book = book, title = BookTitles.title(book)),
                    chapters = pack.chapters.filter { it.book == book },
                    verses = verses,
                    glosses = emptyMap()
                )
                LoadedBook(bookPack, BookIndex.from(bookPack))
            }
            return PackRepository(
                catalog,
                pack.glosses,
                byBook,
                { error("no assets in parseCombined") },
                emptyList(),
                Dispatchers.IO
            )
        }

        fun parse(text: String): PackRepository = parseCombined(text)

        internal suspend fun loadWithOpener(
            assetOpener: (String) -> InputStream
        ): PackRepository = loadOn(Dispatchers.IO, assetOpener)

        internal suspend fun loadOn(
            io: CoroutineDispatcher,
            assetOpener: (String) -> InputStream
        ): PackRepository = withContext(io) { fromCatalog(assetOpener, io) }

        private fun fromCatalog(assetOpener: (String) -> InputStream, io: CoroutineDispatcher): PackRepository {
            val catalogText = readAssetText(assetOpener, CATALOG)
            val catalog = json.decodeFromString(Catalog.serializer(), catalogText)
            val glossCandidates = assetCandidates(
                catalog.glossesAssetGz,
                catalog.glossesAsset,
                GLOSSES_GZ,
                GLOSSES_PLAIN
            )
            return PackRepository(
                catalog,
                glosses = null,
                initialBooks = emptyMap(),
                assetOpener = assetOpener,
                glossCandidates = glossCandidates,
                io = io
            )
        }

        suspend fun load(context: Context): PackRepository {
            instance?.let { return it }
            return withContext(Dispatchers.IO) {
                instance ?: synchronized(this@Companion) {
                    instance ?: run {
                        val appCtx = context.applicationContext
                        val opener: (String) -> InputStream = { path ->
                            appCtx.assets.open(path)
                        }
                        fromCatalog(opener, Dispatchers.IO).also { instance = it }
                    }
                }
            }
        }

        fun clearInstanceForTests() {
            instance = null
        }
    }
}

class AssetTooLargeException(val maxBytes: Int, path: String? = null) :
    IllegalStateException(
        "Asset${path?.let { " $it" } ?: ""} exceeds the $maxBytes-byte limit after decompression"
    )
