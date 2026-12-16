package com.latinpoc.learner.data

object DouayCopy {
    fun joinedLine(english: EnglishLine): String? =
        english.joinedWith?.let { "Joined with verse ${it.substringAfterLast('.')}: the Douay–Rheims prints this verse's English there." }
}
