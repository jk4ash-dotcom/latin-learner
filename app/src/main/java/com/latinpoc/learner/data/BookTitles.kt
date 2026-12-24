package com.latinpoc.learner.data

object BookTitles {
    private val titles = mapOf(
        "Gen" to "Genesis",
        "Exo" to "Exodus",
        "Lev" to "Leviticus",
        "Num" to "Numbers",
        "Deut" to "Deuteronomy",
        "Josh" to "Joshua",
        "Judg" to "Judges",
        "Ruth" to "Ruth",
        "1Sam" to "1 Kings",
        "2Sam" to "2 Kings",
        "1Kgs" to "3 Kings",
        "2Kgs" to "4 Kings",
        "1Chr" to "1 Paralipomenon",
        "2Chr" to "2 Paralipomenon",
        "Ezra" to "1 Esdras",
        "Neh" to "2 Esdras",
        "Tob" to "Tobias",
        "Jdt" to "Judith",
        "Esth" to "Esther",
        "Job" to "Job",
        "Ps" to "Psalms",
        "Prov" to "Proverbs",
        "Eccl" to "Ecclesiastes",
        "Song" to "Canticle of Canticles",
        "Wis" to "Wisdom",
        "Sir" to "Ecclesiasticus",
        "Isa" to "Isaias",
        "Jer" to "Jeremias",
        "Lam" to "Lamentations",
        "Bar" to "Baruch",
        "Ezek" to "Ezechiel",
        "Dan" to "Daniel",
        "Hos" to "Osee",
        "Joel" to "Joel",
        "Amos" to "Amos",
        "Obad" to "Abdias",
        "Jonah" to "Jonas",
        "Mic" to "Micheas",
        "Nah" to "Nahum",
        "Hab" to "Habacuc",
        "Zeph" to "Sophonias",
        "Hag" to "Aggeus",
        "Zech" to "Zacharias",
        "Mal" to "Malachias",
        "1Macc" to "1 Machabees",
        "2Macc" to "2 Machabees",
        "Matt" to "Matthew",
        "Mark" to "Mark",
        "Luke" to "Luke",
        "John" to "John",
        "Acts" to "Acts",
        "Rom" to "Romans",
        "1Cor" to "1 Corinthians",
        "2Cor" to "2 Corinthians",
        "Gal" to "Galatians"
    )

    fun title(osis: String): String = titles[osis] ?: osis

    fun chapterLabel(book: String, chapter: Int): String = "${title(book)} $chapter"

    fun verseLabel(book: String, chapter: Int, verse: Int): String =
        "${title(book)} $chapter:$verse"
}
