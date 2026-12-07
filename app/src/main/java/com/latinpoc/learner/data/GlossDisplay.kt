package com.latinpoc.learner.data

/**
 * UI-facing gloss presentation. Stubs stay clearly labeled.
 */
object GlossDisplay {
    data class Shown(
        val primary: String,
        val senses: List<String>,
        val definition: String?,
        val source: String,
        val policyNote: String?
    )

    fun displayTokens(verse: Verse): List<Token> = verse.words

    fun phoneticLine(token: Token): String =
        token.phonetic + if (token.phoneticPending) " · pending review" else ""

    fun forToken(token: Token, gloss: Gloss?): Shown {
        if (gloss == null) {
            return Shown(
                primary = "[no gloss]",
                senses = emptyList(),
                definition = null,
                source = "",
                policyNote = "Gloss unresolved — pending review."
            )
        }
        val stub = gloss.id.startsWith("stub:") || gloss.source == "stub"
        return Shown(
            primary = gloss.primary,
            senses = gloss.senses,
            definition = gloss.definition,
            source = gloss.source,
            policyNote = when {
                stub -> "Stub — pending review (Whitaker miss)."
                token.phoneticPending -> "Phonetic marked pending for review."
                else -> gloss.note
            }
        )
    }
}
