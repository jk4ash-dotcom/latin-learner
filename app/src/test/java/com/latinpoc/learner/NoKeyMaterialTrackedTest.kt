package com.latinpoc.learner

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test
import java.io.File

class NoKeyMaterialTrackedTest {

    private val repoRoot = File("..").canonicalFile

    private val keyMaterial = Regex(
        """(^|/)([^/]*\.(jks|keystore|p12|pfx|password)|(keystore|key|signing)\.properties)$""",
        RegexOption.IGNORE_CASE
    )

    private fun trackedFiles(): List<String> {
        val process = ProcessBuilder("git", "ls-files")
            .directory(repoRoot)
            .redirectErrorStream(true)
            .start()
        val lines = process.inputStream.bufferedReader().readLines()
        assumeTrue("git ls-files unavailable", process.waitFor() == 0)
        return lines
    }

    @Test
    fun noKeystoreOrPasswordFileIsTracked() {
        assertEquals(emptyList<String>(), trackedFiles().filter(keyMaterial::containsMatchIn))
    }

    @Test
    fun gitignoreBlocksKeyMaterial() {
        val ignored = File(repoRoot, ".gitignore").readLines().map(String::trim).toSet()
        val required = listOf(
            "*.jks", "*.keystore", "*.p12", "*.pfx", "*.password",
            "keystore.properties", "key.properties", "signing.properties"
        )
        assertEquals(emptyList<String>(), required.filterNot(ignored::contains))
    }

    @Test
    fun patternCatchesKeyMaterialNames() {
        listOf("a.p12", "x/y/release.JKS", "key.properties", "app/signing.properties", "k.password")
            .forEach { assertTrue(it, keyMaterial.containsMatchIn(it)) }
        listOf("app/build.gradle.kts", "docs/keynote.md", "reports/password_policy.md")
            .forEach { assertTrue(it, !keyMaterial.containsMatchIn(it)) }
    }
}
