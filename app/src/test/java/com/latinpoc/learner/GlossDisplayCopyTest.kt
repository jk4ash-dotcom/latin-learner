package com.latinpoc.learner

import com.latinpoc.learner.data.Gloss
import com.latinpoc.learner.data.GlossDisplay
import com.latinpoc.learner.data.Token
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Test

class GlossDisplayCopyTest {

    private val token = Token(la = "terra", phonetic = "terra", glossId = "w:terra")
    private val curated = Gloss(id = "curated:terra", primary = "earth", note = "ok")
    private val stub = Gloss(id = "stub:xyz", primary = "[pending review — Whitaker miss]")

    @Test
    fun missingGloss_saysPendingReview() {
        assertEquals("Gloss unresolved — pending review.", GlossDisplay.forToken(token, null).policyNote)
    }

    @Test
    fun stubGloss_saysPendingReview() {
        assertEquals("Stub — pending review (Whitaker miss).", GlossDisplay.forToken(token, stub).policyNote)
    }

    @Test
    fun pendingPhonetic_saysPendingReview() {
        val shown = GlossDisplay.forToken(token.copy(phoneticPending = true), curated)
        assertEquals("Phonetic marked pending for review.", shown.policyNote)
        assertEquals("terra · pending review", GlossDisplay.phoneticLine(token.copy(phoneticPending = true)))
        assertEquals("terra", GlossDisplay.phoneticLine(token))
    }

    @Test
    fun noUserVisibleStringNamesTheReviewer() {
        val shown = listOf(
            GlossDisplay.forToken(token, null).policyNote,
            GlossDisplay.forToken(token, stub).policyNote,
            GlossDisplay.forToken(token.copy(phoneticPending = true), curated).policyNote,
            GlossDisplay.phoneticLine(token.copy(phoneticPending = true))
        )
        for (text in shown) assertFalse(text, text!!.contains("Scriba"))
    }
}
