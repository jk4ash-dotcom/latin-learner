package com.latinpoc.learner

import java.io.ByteArrayInputStream
import java.io.ByteArrayOutputStream
import java.io.FileNotFoundException
import java.io.InputStream
import java.util.zip.GZIPOutputStream

object TestPacks {
    val catalogJson = """
        {
          "name": "latin-learner-test",
          "version": "0.1.19-poc-test",
          "scope": "JVM fixture",
          "books": [
            {
              "osis": "Gen",
              "title": "Genesis",
              "chapters": 1,
              "verses": 2,
              "asset": "data/books/Gen.json",
              "assetGz": "data/books/Gen.json.gz"
            }
          ],
          "glossesAsset": "data/glosses.json",
          "glossesAssetGz": "data/glosses.json.gz",
          "totals": { "books": 1, "verses": 2, "glosses": 2 }
        }
    """.trimIndent()

    val glossesJson = """
        {
          "curated:deus": {
            "id": "curated:deus",
            "primary": "God",
            "senses": ["God", "deity"],
            "source": "curated",
            "definition": "the true God",
            "note": "Biblical primary"
          },
          "stub:xyz": {
            "id": "stub:xyz",
            "primary": "xyz",
            "senses": [],
            "source": "stub"
          }
        }
    """.trimIndent()

    val bookJson = """
        {
          "meta": {
            "name": "latin-learner-test",
            "version": "0.1.19-poc-test",
            "book": "Gen",
            "title": "Genesis",
            "scope": "JVM fixture"
          },
          "chapters": [
            {
              "book": "Gen",
              "chapter": 1,
              "verseIds": ["Gen.1.1", "Gen.1.2"]
            }
          ],
          "verses": [
            {
              "id": "Gen.1.1",
              "book": "Gen",
              "chapter": 1,
              "verse": 1,
              "latin": "Deus",
              "english": { "text": "God", "source": "Douay-Rheims Challoner", "license": "Public Domain" },
              "words": [
                {
                  "la": "Deus",
                  "phonetic": "dé-us",
                  "phoneticScheme": "ecclesiastical-italianate-v1",
                  "phoneticPending": false,
                  "glossId": "curated:deus"
                }
              ]
            },
            {
              "id": "Gen.1.2",
              "book": "Gen",
              "chapter": 1,
              "verse": 2,
              "latin": "xyz",
              "english": { "text": "xyz", "source": "Douay-Rheims Challoner", "license": "Public Domain" },
              "words": [
                {
                  "la": "xyz",
                  "phonetic": "ks",
                  "phoneticScheme": "ecclesiastical-italianate-v1",
                  "phoneticPending": true,
                  "glossId": "stub:xyz"
                }
              ]
            }
          ],
          "glosses": {}
        }
    """.trimIndent()

    class FakeAssets(initial: Map<String, ByteArray>) {
        val files: MutableMap<String, ByteArray> = initial.toMutableMap()
        val opens = mutableListOf<String>()
        val opener: (String) -> InputStream = { path ->
            opens += path
            val body = files[path] ?: throw FileNotFoundException(path)
            ByteArrayInputStream(body)
        }
    }

    fun fakeAssets(vararg overrides: Pair<String, ByteArray>) = FakeAssets(
        mapOf(
            "data/catalog.json" to catalogJson.toByteArray(),
            "data/glosses.json" to glossesJson.toByteArray(),
            "data/books/Gen.json" to bookJson.toByteArray()
        ) + overrides
    )

    fun gzip(text: String): ByteArray {
        val out = ByteArrayOutputStream()
        GZIPOutputStream(out).use { it.write(text.toByteArray()) }
        return out.toByteArray()
    }
}
