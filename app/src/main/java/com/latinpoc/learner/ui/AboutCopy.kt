package com.latinpoc.learner.ui

import com.latinpoc.learner.data.CatalogTotals

object AboutCopy {
    const val SECURITY = "Works offline; no internet permission."

    fun totalsLine(totals: CatalogTotals): String =
        "${count(totals.books, "book", "books")} · " +
            "${count(totals.verses, "verse", "verses")} · " +
            count(totals.glosses, "gloss entry", "gloss entries")

    private fun count(n: Int, one: String, many: String): String = "$n ${if (n == 1) one else many}"
}
