package com.latinpoc.learner

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File

class NoKeyMaterialTrackedTest {

    private val repoRoot = File("..").canonicalFile

    private fun runCheck(root: File): Pair<Int, String> {
        val process = ProcessBuilder("python3", File(repoRoot, "tools/check_no_key_material.py").path, root.path)
            .redirectErrorStream(true)
            .start()
        val output = process.inputStream.bufferedReader().readText()
        return process.waitFor() to output
    }

    @Test
    fun noKeystoreOrPasswordFileIsTracked() {
        val (code, output) = runCheck(repoRoot)
        assertEquals(output, 0, code)
    }

    @Test
    fun checkFailsOutsideAGitRepository() {
        val empty = java.nio.file.Files.createTempDirectory("no-git").toFile()
        try {
            val (code, output) = runCheck(empty)
            assertEquals(output, 2, code)
        } finally {
            empty.deleteRecursively()
        }
    }

    @Test
    fun gitignoreBlocksKeyMaterialInAnyCase() {
        val samples = listOf(
            "a.jks", "a.JKS", "a.keystore", "a.KEYSTORE", "a.p12", "a.P12", "a.pfx", "a.PFX",
            "a.password", "a.PASSWORD", "a.pem", "a.PEM", "a.key", "a.KEY", "a.pk8", "a.PK8",
            "a.der", "a.DER", "a.jceks", "a.JCEKS",
            "keystore.properties", "KEYSTORE.properties", "key.properties", "Key.properties",
            "signing.properties", "SIGNING.properties", "KEYSTORE.PROPERTIES", "Key.Properties", "SIGNING.PROPERTIES",
            "sub/dir/signing.Properties"
        )
        val notIgnored = samples.filter { sample ->
            val process = ProcessBuilder("git", "check-ignore", "-q", "--no-index", sample)
                .directory(repoRoot)
                .start()
            process.waitFor() != 0
        }
        assertEquals(emptyList<String>(), notIgnored)
    }
}
