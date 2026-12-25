package com.latinpoc.learner

import com.latinpoc.learner.data.Gloss
import com.latinpoc.learner.data.PackRepository
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNotNull
import org.junit.Assert.assertTrue
import org.junit.BeforeClass
import org.junit.Test
import java.io.File
import java.io.FileNotFoundException

class ScribaRound5NotesTest {

    companion object {
        private val assets = File("src/main/assets")
        private lateinit var repo: PackRepository

        @JvmStatic
        @BeforeClass
        fun loadShippedPack() {
            repo = runBlocking {
                PackRepository.loadWithOpener { path ->
                    val file = File(assets, path)
                    if (!file.isFile) throw FileNotFoundException(path)
                    file.inputStream()
                }.also {
                    it.ensureBook("Gen")
                    it.ensureGlosses()
                }
            }
        }

        private val agentNames = Regex(
            """(?i)\b(?:sofer|scriba|mahomes|andy|critic|argus|grammateus|producer|profiler|sleuth|scenery|narrative|""" +
                """designer|systems|eggbot|balance and qa|james|kelly|pending[\p{IsWhite_Space}_-]++(?:james|review))\b|(?-i:\bTerrain\b)""",
        )
        private val processWording = Regex(
            """\bflags?\s+\d|and sweep\b|do not force|marked the line|companion row|\bwave-?\s?\d|curated:""",
            RegexOption.IGNORE_CASE,
        )
        private val leftoverWords = Regex(
            "stub|whitaker|dictline|unshippable|never|covers|high-freq|mirror|verse-context|align with|" +
                "curated:|\\bw:|wave\\s*\\d|v0\\.1|override|\\bscriba\\b|reviewer|sole primary|keep etym|over bare|unless surface|default surface",
            RegexOption.IGNORE_CASE,
        )
        private val leftoverShapes = listOf(
            Regex("""\(\s*[,)/]"""),
            Regex("""[,/]\s*\)"""),
            Regex("""^\s*[/,)]"""),
            Regex("""\s/\s?\d"""),
            Regex("""\d+\.\d+"""),
            Regex("""\bgen\.?\s?\d""", RegexOption.IGNORE_CASE),
            Regex("""(?<!\.)\.\.(?!\.)"""),
            Regex("""\s[,;]"""),
            Regex("""\b(?:N|V|ADJ)\b"""),
            Regex("""(?<!out )\b(?:do|to|of)\.$"""),
        )

        fun leftovers(note: String): List<String> =
            leftoverWords.findAll(note).map { it.value }.toList() +
                leftoverShapes.filter { it.containsMatchIn(note) }.map { it.pattern } +
                listOfNotNull("unbalanced parentheses".takeIf { note.count { it == '(' } != note.count { it == ')' } })
    }

    private fun gloss(key: String) = repo.gloss("curated:$key")!!

    private fun tokenGloss(verse: String, surface: String) =
        repo.gloss(repo.verse(verse)!!.words.single { it.la.lowercase() == surface }.glossId)!!

    @Test
    fun noShippedNoteCarriesDeveloperTextOrAFragment() {
        val offenders = runBlocking { repo.ensureGlosses() }.values
            .filter { g -> g.note?.let { leftovers(it).isNotEmpty() } == true }
        assertTrue(offenders.take(5).joinToString { "${it.id}: ${it.note}" }, offenders.isEmpty())
    }

    @Test
    fun noShippedGlossNamesAnAgentOrCarriesProcessWording() {
        val offenders = runBlocking { repo.ensureGlosses() }.values.filter { g ->
            agentTextIn(g).isNotEmpty()
        }
        assertTrue(offenders.take(5).joinToString { "${it.id}: ${it.source} / ${it.note}" }, offenders.isEmpty())
    }

    private fun agentTextIn(g: Gloss): List<String> {
        val exemptDefs = mapOf(
            "curated:scribe_2sam" to "scriba; noun m. nom. sg.",
            "curated:scribae_3kgs" to "scriba; noun m. nom. pl.",
            "curated:scriba_4kgs" to "scriba; noun m. nom. sg.",
            "curated:scribam_4kgs" to "scriba; noun m. acc. sg.",
            "curated:scribae_4kgs" to "scriba; noun m. dat. sg.",
            "curated:scriba_1chr" to "scriba; noun m. nom. sg.",
            "curated:scribarum_1chr" to "scriba; noun m. gen. pl.",
            "curated:scribae_gen_2chr" to "scriba; noun m. gen. sg.",
            "curated:scribae_ezra" to "scriba; noun m. dat. sg.",
            "curated:scribaeque_neh" to "scriba; noun m. gen. sg. + -que",
            "curated:scribis_esth" to "scriba; noun m. abl. pl.",
            "curated:scribae_ps" to "scriba; noun m. gen. sg.",
            "curated:scribas_1macc" to "scriba; noun m. acc. pl.",
            "curated:scribae_c23v14_matt" to "scriba; noun m. voc. pl.",
            "curated:scribae_c8v3_john" to "scriba; noun m. nom. pl.",
        )
        val exemptPrimaries = mapOf(
            "curated:jacobus_matt" to "James",
            "curated:jacobi_matt" to "of James",
            "curated:jacobum_matt" to "James",
            "curated:jacobo_mark" to "James",
            "curated:jacobus_c1v1_jas" to "James",
        )
        val exemptNotes = mapOf(
            "curated:deum_c3v9_jas" to "Greek check: Greek James 3:9 in SBLGNT reads ἐν αὐτῇ εὐλογοῦμεν τὸν κύριον καὶ πατέρα ('with it we bless the Lord and Father'). Latin has 'In ipsa benedicimus Deum et Patrem' ('with it we bless God and the Father'), reflecting the reading θεόν ('God') found in many Greek manuscripts.",
            "curated:deus_c1v12_jas" to "Greek check: Greek James 1:12 in SBLGNT reads ὃν ἐπηγγείλατο τοῖς ἀγαπῶσιν αὐτόν ('which he promised to those who love him'), with no expressed subject. Latin has 'quam repromisit Deus diligentibus se', adding 'Deus'. Latin-only wording (no Greek counterpart in this verse).",
            "curated:deus_c2v5_jas" to "Greek check: Greek James 2:5 in SBLGNT reads ἧς ἐπηγγείλατο τοῖς ἀγαπῶσιν αὐτόν ('which he promised to those who love him'), with no expressed subject; the earlier 'Deus elegit' in the same verse does match ὁ θεός. Latin has 'quod repromisit Deus diligentibus se', adding a second 'Deus'. Latin-only wording (no Greek counterpart in this verse).",
            "curated:diabolica_c3v15_jas" to "Greek check: Greek James 3:15 ends ἀλλὰ ἐπίγειος, ψυχική, δαιμονιώδης ('but earthly, unspiritual, demonic'). δαιμονιώδης means 'demonic, devilish'; Latin diabolica ('devilish') renders it with an adjective formed from diabolus.",
            "curated:fidem_c2v14_jas" to "Catholic scholarship (Ignatius Catholic Study Bible and Douay-Rheims): St. James distinguishes living faith formed by charity from dead intellectual assent without works, harmonizing with St. Paul (Gal 5:6).",
            "curated:fides_c2v20_jas" to "Greek check: Greek James 2:20 in SBLGNT reads ἡ πίστις χωρὶς τῶν ἔργων ἀργή ἐστιν ('faith without works is idle, useless'). Latin has 'fides sine operibus mortua est' ('faith without works is dead'), reflecting the reading νεκρά ('dead') found in many Greek manuscripts; 2:17 and 2:26 have νεκρά in SBLGNT as well.",
            "curated:jacobus_c1v1_jas" to "Catholic scholarship (Ignatius Catholic Study Bible and Haydock): traditionally St. James the Less, bishop of Jerusalem and kinsman of the Lord (Gal 1:19), addressing Jewish Christians scattered among the nations.",
            "curated:judas_c1v1_jude" to "Catholic scholarship (Ignatius Catholic Study Bible and Douay-Rheims): St. Jude Thaddaeus, brother of St. James the Less and kinsman of the Lord, writes to defend apostolic orthodoxy against libertine false teachers.",
            "curated:judicans_c3v17_jas" to "Greek check: Greek James 3:17 describes the wisdom from above as ἀδιάκριτος, ἀνυπόκριτος. ἀδιάκριτος can mean 'impartial, without discrimination' or 'unwavering, without doubting'; Latin 'non judicans' reflects the first sense.",
            "curated:judicatis_c2v4_jas" to "Greek check: Greek James 2:4 reads οὐ διεκρίθητε ἐν ἑαυτοῖς. διακρίνω here means 'to make a distinction, discriminate' (it can also mean 'to doubt', as at 1:6); Latin judicatis ('you judge') expresses the judging involved in such partiality.",
            "curated:liberare_c4v12_jas" to "Greek check: Greek James 4:12 reads ὁ δυνάμενος σῶσαι καὶ ἀπολέσαι ('who is able to save and to destroy'). σῴζω means 'to save'; Latin liberare ('to set free, deliver') gives a related sense, and the Latin puts the two verbs in the reverse order ('perdere et liberare').",
            "curated:misericordia_c2v13_jas" to "Greek check: Greek James 2:13 reads ἡ γὰρ κρίσις ἀνέλεος τῷ μὴ ποιήσαντι ἔλεος ('for judgment is merciless to the one who has shown no mercy'). ἀνέλεος is a single adjective meaning 'merciless, without mercy'; Latin expresses it as 'sine misericordia' ('without mercy').",
            "curated:nuntios_c2v25_jas" to "Greek check: Greek James 2:25 reads ὑποδεξαμένη τοὺς ἀγγέλους ('having received the messengers'). ἄγγελος means 'messenger' here, as in the story of Rahab; Latin nuntios ('messengers') gives that sense.",
            "curated:salutem_c1v1_jas" to "Greek check: Greek James 1:1 ends with χαίρειν ('greetings', literally 'to rejoice'), the usual opening greeting of a Greek letter. Latin has 'salutem' ('greeting, health'), the usual opening of a Latin letter. Both are epistolary greeting formulas.",
            "curated:salvemini_c5v16_jas" to "Greek check: Greek James 5:16 reads εὔχεσθε ὑπὲρ ἀλλήλων ὅπως ἰαθῆτε ('pray for one another, so that you may be healed'). ἰάομαι means 'to heal'; Latin 'ut salvemini' ('that you may be saved') uses salvo, which can include healing and deliverance.",
            "curated:spiritus_c4v5_jas" to "Greek check: Greek James 4:5 reads πρὸς φθόνον ἐπιποθεῖ τὸ πνεῦμα ὃ κατῴκισεν ἐν ἡμῖν ('the spirit which he made to dwell in us longs jealously', or 'does the spirit . long enviously?'). Latin has 'Ad invidiam concupiscit spiritus qui habitat in vobis' ('the spirit that dwells in you covets unto envy'). SBLGNT has κατῴκισεν ('caused to dwell') and ἡμῖν ('us'); Latin habitat ('dwells') and vobis ('you') reflect the readings κατῴκησεν and ὑμῖν found in many Greek manuscripts. The subject and sense of the clause are disputed.",
        )
        val exemptSources = setOf(
            "curated Biblical Latin (James); reviewed",
            "curated Biblical Latin (James); Greek check",
        )
        val exemptPrimary = exemptPrimaries[g.id] == g.primary
        val exemptDef = exemptDefs[g.id] == g.definition
        val exemptNote = exemptNotes[g.id] == g.note
        val exemptSource = g.source in exemptSources
        val normalizedId = if (g.id == "curated:scriba_4kgs" || g.id == "curated:scriba_1chr") null else g.id.replace(':', ' ').replace('_', ' ')
        val named = listOfNotNull(normalizedId, if (exemptPrimary) null else g.primary, if (exemptDef) null else g.definition, if (exemptNote) null else g.note, if (exemptSource) null else g.source) + g.senses.filterNot { exemptPrimary && it == g.primary }
        return named.filter { agentNames.containsMatchIn(it) || processWording.containsMatchIn(it) }
    }

    @Test
    fun theNameGuardReadsTheDefinitionAndExemptsOnlyTheScribeLemma() {
        val scribe = runBlocking { repo.ensureGlosses() }.getValue("curated:scribe_2sam")
        assertEquals("scriba; noun m. nom. sg.", scribe.definition)
        assertTrue(agentTextIn(scribe).isEmpty())
        assertTrue(agentTextIn(scribe.copy(definition = "scriba; noun")).isNotEmpty())
        assertTrue(agentTextIn(scribe.copy(id = "curated:scribe_2sam_x")).isNotEmpty())
        assertTrue(agentTextIn(scribe.copy(note = "Checked by Scriba.")).isNotEmpty())
        assertTrue(agentTextIn(scribe.copy(definition = "Do not force.")).isNotEmpty())
    }

    @Test
    fun theNameGuardFlagsEachAgentNameAndProcessPhrase() {
        for (text in listOf("Sofer via Mahomes", "Hebrew check by Sofer", "Andy", "Critic note", "Argus", "Scriba", "Grammateus",
                "Producer", "profiler", "Sleuth", "Terrain", "Scenery", "Narrative", "Designer", "Systems", "eggbot", "Balance and QA",
                "James", "Kelly", "kelly", "pending-james", "Pending James", "pending review", "pending-review", "pending_review", "pending  review", "pending\u00a0review", "pending\u2003review")) {
            assertTrue(text, agentNames.containsMatchIn(text))
        }
        for (text in listOf("(Sofer flag 31 and sweep)", "Do not force.", "Sofer marked the line uncertain", "curated:domino", "Wave-2 stub")) {
            assertTrue(text, agentNames.containsMatchIn(text) || processWording.containsMatchIn(text))
        }
        for (text in listOf("dexterous/handy", "bear/carry/take/fetch/sweep/snatch away", "curated Biblical Latin (Exodus); Hebrew check", "terrain", "systematic", "Jamesson", "pendingreview")) {
            assertFalse(text, agentNames.containsMatchIn(text) || processWording.containsMatchIn(text))
        }
    }

    @Test
    fun theNameGuardHandlesALongRunOfSpaces() {
        val spaces = " ".repeat(10_000)
        assertTrue(agentNames.containsMatchIn("pending" + spaces + "review"))
        assertTrue(agentNames.containsMatchIn("pending" + "\u00a0".repeat(10_000) + "james"))
        assertFalse(agentNames.containsMatchIn("pending" + spaces + "leprosy"))
    }

    @Test
    fun noGlossAwaitsFinalWording() {
        val awaiting = runBlocking { repo.ensureGlosses() }.values.filter { it.source.contains("awaiting") }
        assertEquals(emptyList<String>(), awaiting.map { it.id })
        val tokens = runBlocking { repo.ensureBook("Lev") }.verses.flatMap { it.words }
        assertEquals(0, tokens.count { repo.gloss(it.glossId)!!.source.contains("awaiting") })
        assertEquals("they should profane", repo.gloss(tokens.first { it.la == "contaminent" }.glossId)!!.primary)
        assertEquals("you (pl.) should serve", repo.gloss(tokens.first { it.la == "serviretis" }.glossId)!!.primary)
    }

    @Test
    fun leprosyOnAPersonShipsAsPlainLeprosy() {
        val expected = mapOf(
            "lepra_people_lepra" to "leprosy", "lepra_people_lepra_tsaraat" to "leprosy", "lepra_people_lepram" to "leprosy",
            "lepra_people_lepram_tsaraat" to "leprosy", "lepra_people_leprae" to "of leprosy", "lepra_people_leprae_tsaraat" to "of leprosy",
            "lepra_people_leprosus" to "leprous", "lepra_people_leprosus_tsaraat" to "leprous",
            "lepra_people_leprosi_tsaraat" to "of the leprous person", "lepra_people_related_maculatus_tsaraat" to "afflicted",
        )
        assertEquals(expected, expected.keys.associateWith { gloss(it).primary })
        val banned = Regex("""\(tsara'at\)|person with leprosy|skin disease""", RegexOption.IGNORE_CASE)
        for (key in expected.keys) {
            val g = gloss(key)
            assertFalse(key, (listOfNotNull(g.primary, g.definition, g.note) + g.senses).any { banned.containsMatchIn(it) })
        }
        val verse = runBlocking { repo.ensureBook("Lev") }.verses.single { it.id == "Lev.14.54" }
        assertEquals("of leprosy", repo.gloss(verse.words[4].glossId)!!.primary)
    }

    @Test
    fun everyHebrewCheckGlossKeepsANote() {
        val glosses = runBlocking { repo.ensureGlosses() }.values
        val hebrew = glosses.filter { it.source.endsWith("Hebrew check") }
        assertEquals(571, hebrew.count { it.source == "curated Biblical Latin (Exodus); Hebrew check" })
        assertEquals(393, hebrew.count { it.source == "curated Biblical Latin (Leviticus); Hebrew check" })
        assertEquals(94, hebrew.count { it.source == "curated Biblical Latin (Numbers); Hebrew check" })
        assertEquals(87, hebrew.count { it.source == "curated Biblical Latin (Deuteronomy); Hebrew check" })
        assertEquals(17, hebrew.count { it.source == "curated Biblical Latin (Joshua); Hebrew check" })
        assertEquals(72, hebrew.count { it.source == "curated Biblical Latin (Judges); Hebrew check" })
        assertEquals(43, hebrew.count { it.source == "curated Biblical Latin (Ruth); Hebrew check" })
        assertEquals(6, hebrew.count { it.source == "curated Biblical Latin (1 Kings); Hebrew check" })
        assertEquals(5, hebrew.count { it.source == "curated Biblical Latin (2 Kings); Hebrew check" })
        assertEquals(4, hebrew.count { it.source == "curated Biblical Latin (3 Kings); Hebrew check" })
        assertEquals(10, hebrew.count { it.source == "curated Biblical Latin (4 Kings); Hebrew check" })
        assertEquals(9, hebrew.count { it.source == "curated Biblical Latin (1 Paralipomenon); Hebrew check" })
        assertEquals(34, hebrew.count { it.source == "curated Biblical Latin (2 Paralipomenon); Hebrew check" })
        assertEquals(22, hebrew.count { it.source == "curated Biblical Latin (1 Esdras); Hebrew check" })
        assertEquals(12, hebrew.count { it.source == "curated Biblical Latin (2 Esdras); Hebrew check" })
        assertEquals(6, hebrew.count { it.source == "curated Biblical Latin (Esther); Hebrew check" })
        assertEquals(18, hebrew.count { it.source == "curated Biblical Latin (Job); Hebrew check" })
        assertEquals(37, hebrew.count { it.source == "curated Biblical Latin (Psalms); Hebrew check" })
        assertEquals(27, hebrew.count { it.source == "curated Biblical Latin (Proverbs); Hebrew check" })
        assertEquals(1, hebrew.count { it.source == "curated Biblical Latin (Ecclesiastes); Hebrew check" })
        assertEquals(2, hebrew.count { it.source == "curated Biblical Latin (Canticle of Canticles); Hebrew check" })
        assertEquals(35, hebrew.count { it.source == "curated Biblical Latin (Isaias); Hebrew check" })
        assertEquals(38, hebrew.count { it.source == "curated Biblical Latin (Jeremias); Hebrew check" })
        assertEquals(7, hebrew.count { it.source == "curated Biblical Latin (Lamentations); Hebrew check" })
        assertEquals(47, hebrew.count { it.source == "curated Biblical Latin (Ezechiel); Hebrew check" })
        assertEquals(12, hebrew.count { it.source == "curated Biblical Latin (Daniel); Hebrew check" })
        assertEquals(28, hebrew.count { it.source == "curated Biblical Latin (Osee); Hebrew check" })
        assertEquals(16, hebrew.count { it.source == "curated Biblical Latin (Joel); Hebrew check" })
        assertEquals(20, hebrew.count { it.source == "curated Biblical Latin (Amos); Hebrew check" })
        assertEquals(1, hebrew.count { it.source == "curated Biblical Latin (Abdias); Hebrew check" })
        assertEquals(9, hebrew.count { it.source == "curated Biblical Latin (Jonas); Hebrew check" })
        assertEquals(15, hebrew.count { it.source == "curated Biblical Latin (Micheas); Hebrew check" })
        assertEquals(19, hebrew.count { it.source == "curated Biblical Latin (Nahum); Hebrew check" })
        assertEquals(12, hebrew.count { it.source == "curated Biblical Latin (Habacuc); Hebrew check" })
        assertEquals(15, hebrew.count { it.source == "curated Biblical Latin (Sophonias); Hebrew check" })
        assertEquals(6, hebrew.count { it.source == "curated Biblical Latin (Aggeus); Hebrew check" })
        assertEquals(5, hebrew.count { it.source == "curated Biblical Latin (Zacharias); Hebrew check" })
        assertEquals(18, hebrew.count { it.source == "curated Biblical Latin (Malachias); Hebrew check" })
        assertEquals(571 + 393 + 94 + 87 + 17 + 72 + 43 + 6 + 5 + 4 + 10 + 9 + 34 + 22 + 12 + 6 + 18 + 37 + 27 + 1 + 2 + 35 + 38 + 7 + 47 + 12 + 28 + 16 + 20 + 1 + 9 + 15 + 19 + 12 + 15 + 6 + 5 + 18, hebrew.size)
        assertEquals(2160, glosses.count { it.note?.contains("Hebrew check") == true })
        assertEquals(13, glosses.count { it.note?.contains("Aramaic check") == true })
        val emptied = glosses.filter { it.note != null && it.note!!.isBlank() } + hebrew.filter { it.note.isNullOrBlank() }
        assertTrue(emptied.take(5).joinToString { it.id }, emptied.isEmpty())
    }

    @Test
    fun everyGreekCheckGlossKeepsANote() {
        val glosses = runBlocking { repo.ensureGlosses() }.values
        val greekSource = glosses.filter { it.source.endsWith("Greek check") }
        assertEquals(17, greekSource.count { it.source == "curated Biblical Latin (Tobias); Greek check" })
        assertEquals(4, greekSource.count { it.source == "curated Biblical Latin (Judith); Greek check" })
        assertEquals(4, greekSource.count { it.source == "curated Biblical Latin (Esther); Greek check" })
        assertEquals(13, greekSource.count { it.source == "curated Biblical Latin (Wisdom); Greek check" })
        assertEquals(29, greekSource.count { it.source == "curated Biblical Latin (Ecclesiasticus); Greek check" })
        assertEquals(4, greekSource.count { it.source == "curated Biblical Latin (Baruch); Greek check" })
        assertEquals(3, greekSource.count { it.source == "curated Biblical Latin (Daniel); Greek check" })
        assertEquals(102, greekSource.count { it.source == "curated Biblical Latin (1 Machabees); Greek check" })
        assertEquals(85, greekSource.count { it.source == "curated Biblical Latin (2 Machabees); Greek check" })
        assertEquals(76, greekSource.count { it.source == "curated Biblical Latin (Matthew); Greek check" })
        assertEquals(53, greekSource.count { it.source == "curated Biblical Latin (Mark); Greek check" })
        assertEquals(64, greekSource.count { it.source == "curated Biblical Latin (Luke); Greek check" })
        assertEquals(59, greekSource.count { it.source == "curated Biblical Latin (John); Greek check" })
        assertEquals(80, greekSource.count { it.source == "curated Biblical Latin (Acts); Greek check" })
        assertEquals(97, greekSource.count { it.source == "curated Biblical Latin (Romans); Greek check" })
        assertEquals(60, greekSource.count { it.source == "curated Biblical Latin (1 Corinthians); Greek check" })
        assertEquals(21, greekSource.count { it.source == "curated Biblical Latin (2 Corinthians); Greek check" })
        assertEquals(14, greekSource.count { it.source == "curated Biblical Latin (Galatians); Greek check" })
        assertEquals(19, greekSource.count { it.source == "curated Biblical Latin (Ephesians); Greek check" })
        assertEquals(18, greekSource.count { it.source == "curated Biblical Latin (Philippians); Greek check" })
        assertEquals(21, greekSource.count { it.source == "curated Biblical Latin (Colossians); Greek check" })
        assertEquals(13, greekSource.count { it.source == "curated Biblical Latin (1 Thessalonians); Greek check" })
        assertEquals(12, greekSource.count { it.source == "curated Biblical Latin (2 Thessalonians); Greek check" })
        assertEquals(16, greekSource.count { it.source == "curated Biblical Latin (1 Timothy); Greek check" })
        assertEquals(18, greekSource.count { it.source == "curated Biblical Latin (2 Timothy); Greek check" })
        assertEquals(11, greekSource.count { it.source == "curated Biblical Latin (Titus); Greek check" })
        assertEquals(5, greekSource.count { it.source == "curated Biblical Latin (Philemon); Greek check" })
        assertEquals(26, greekSource.count { it.source == "curated Biblical Latin (Hebrews); Greek check" })
        assertEquals(13, greekSource.count { it.source == "curated Biblical Latin (James); Greek check" })
        assertEquals(15, greekSource.count { it.source == "curated Biblical Latin (1 Peter); Greek check" })
        assertEquals(13, greekSource.count { it.source == "curated Biblical Latin (2 Peter); Greek check" })
        assertEquals(26, greekSource.count { it.source == "curated Biblical Latin (1 John); Greek check" })
        assertEquals(2, greekSource.count { it.source == "curated Biblical Latin (2 John); Greek check" })
        assertEquals(2, greekSource.count { it.source == "curated Biblical Latin (3 John); Greek check" })
        assertEquals(7, greekSource.count { it.source == "curated Biblical Latin (Jude); Greek check" })
        assertEquals(36, greekSource.count { it.source == "curated Biblical Latin (Revelation); Greek check" })
        assertEquals(17 + 4 + 4 + 13 + 29 + 4 + 3 + 102 + 85 + 76 + 53 + 64 + 59 + 80 + 97 + 60 + 21 + 14 + 19 + 18 + 21 + 13 + 12 + 16 + 18 + 11 + 5 + 26 + 13 + 15 + 13 + 26 + 2 + 2 + 7 + 36, greekSource.size)
        val greekNotes = glosses.filter { it.note?.contains("Greek check:") == true }
        assertEquals(2378, greekNotes.size)
        assertTrue(greekSource.all { !it.note.isNullOrBlank() && it.note!!.contains("Greek check:") })
    }

    @Test
    fun theGuardFlagsEveryKnownLeftover() {
        val bad = listOf(
            "esse 3sg future — fill stub.", "Fill Stub.", "not Whitaker miss", "Noun aqua — NEVER aquor.", "/3.13 me — accusative of ego.",
            "Relative quae/quæ ().", "Admah (, 40.7)", "terra gen./dat./nom.pl. (incl.", "Covers nomenque.", "High-freq deditque",
            "Elsewhere Adæ/Adae → Adam (gen.) curated:adae.", "Ada (Gen.4.23)", "Perfect pl..", "name N.", "best ADJ.", "hid (V).",
            "x w:adam", "Wave 7", "v0.1.11", "Pending Scriba", "Probable (reviewer confidence: probable)", "Mirror Ada pattern",
            "ne — lest / do.", "ūnus dat. to.", "kind of.", "dō ( , x)", "dō (/14.8)", "dō ,", "see Gen 3.17", "Align with suo",
        )
        for (note in bad) assertTrue(note, leftovers(note).isNotEmpty())
        val good = listOf(
            "Noun aqua.", "terra gen./dat./nom.pl. (incl. terræ).", "Probable sense.", "Gloss ≠ verse translation.",
            "hic, dat./abl. pl. (not English 'his').",
        )
        for (note in good) assertEquals(note, emptyList<String>(), leftovers(note))
    }

    @Test
    fun adaeIsDativeAtAllThreeVerses() {
        for (verse in listOf("Gen.2.20", "Gen.3.17", "Gen.3.21")) {
            val g = tokenGloss(verse, "adæ")
            assertEquals(verse, "to/for Adam (dat.)", g.primary)
            assertEquals("Adam; dat. sg.", g.definition)
            assertEquals("Adæ — dative of Adam.", g.note)
        }
    }

    @Test
    fun esausAdaIsNotLamechsAda() {
        for (verse in listOf("Gen.36.2", "Gen.36.4", "Gen.36.10", "Gen.36.12", "Gen.36.16")) {
            val g = tokenGloss(verse, "ada")
            assertEquals(verse, "Ada (Adah, Esau's wife)", g.primary)
            assertFalse(g.definition!!.contains("Lamech"))
            assertEquals("Ada (Adah), wife of Esau.", g.note)
        }
        for (verse in listOf("Gen.4.19", "Gen.4.20")) assertEquals("Ada (Lamech's wife)", tokenGloss(verse, "ada").primary)
        assertEquals("Ada (Adah), wife of Lamech", gloss("ada").definition)
        assertEquals(
            "Ada (Adah), wife of Lamech. At 4:23 Adæ is dative: 'to his wives Ada and Sella'.",
            tokenGloss("Gen.4.23", "adæ").note,
        )
    }

    @Test
    fun plainWordsTrapsAreBack() {
        assertEquals("Here faciēs is the future of faciō: 'you will make / do'. Elsewhere faciēs means 'face'.", gloss("facies_make").note)
        assertEquals("Noun faciēs, face.", gloss("facies").note)
        assertEquals("faciēs, acc. sg.", gloss("faciem").note)
        assertEquals("os, ossis: bone. (Elsewhere ōs, ōris: mouth.)", gloss("os_bone").note)
        assertEquals("Noun domus, house.", gloss("domus").note)
        assertEquals("domus, locative: at home.", gloss("domi").note)
        assertEquals("deus, nom. pl.: gods.", gloss("dii").note)
        assertEquals("dō, 2 sg. imperative.", gloss("da").note)
        assertEquals("Vulgate wordplay: virago from vir (de viro sumpta est).", gloss("virago").note)
        assertEquals("hic, dat./abl. pl. (not English 'his').", gloss("his").note)
    }

    @Test
    fun lostGrammarLinesAreBack() {
        val expected = mapOf(
            "tibi" to "Dative of tu.", "ero" to "esse 1sg future.", "mecum" to "mēcum = cum + mē.", "vobiscum" to "vōbīscum = cum + vōbīs.",
            "balam" to "Acc. of Bala/Bilhah.", "sarae" to "Gen./dat. of Sara (Saræ).", "dixerunt" to "Perfect pl. of dīcō.",
            "terrae" to "terra gen./dat./nom.pl. (incl. terræ).", "nomen" to "Noun nomen — name.",
        )
        for ((key, note) in expected) assertEquals(key, note, gloss(key).note)
    }

    @Test
    fun theNeNoteKeepsItsNot() {
        assertEquals("ne — lest / do not (ne comedas).", gloss("ne").note)
        assertTrue(gloss("ne").note!!.contains("do not"))
    }

    private val dangling = Regex("""(?<!out )\b(?:do|to|of)\.$""")

    @Test
    fun noGlossTextEndsOnADanglingFunctionWord() {
        val offenders = runBlocking { repo.ensureGlosses() }.values.flatMap { g ->
            (listOf("note" to g.note, "primary" to g.primary, "definition" to g.definition) + g.senses.map { "sense" to it })
                .filter { (_, text) -> text != null && dangling.containsMatchIn(text) }
                .map { (field, text) -> "${g.id} $field: $text" }
        }
        assertTrue(offenders.take(5).joinToString(), offenders.isEmpty())
    }

    @Test
    fun theDanglingCheckFlagsTruncatedTextAndSparesRealEndings() {
        for (text in listOf("lest / do.", "ūnus dat. to.", "kind of.")) assertTrue(text, dangling.containsMatchIn(text))
        for (text in listOf("to bow down to", "from / out of.", "I shall do")) assertFalse(text, dangling.containsMatchIn(text))
    }

    @Test
    fun roundSixNotesUseScribasText() {
        val expected = mapOf(
            "meis" to "meus-family, dat./abl. pl. (ossibus meis).", "adam" to "Adam — proper name.",
            "anima" to "Noun anima — living soul.", "genus" to "Noun genus — kind/race/stock (juxta genus suum: after its kind).",
            "suo" to "Possessive suus, m./n. dat./abl.", "uni" to "ūnus, dat. sg.: one.",
            "pro_inplace" to "pro (+ abl.) — in place of (pro ea).", "cui" to "Relative/interrogative quī, dat. sg.",
            "nomen" to "Noun nomen — name.", "peccatum" to "Noun peccatum — sin.", "quare" to "quare — why.",
        )
        for ((key, note) in expected) assertEquals(key, note, gloss(key).note)
    }

    @Test
    fun noGlossTextCarriesAPartOfSpeechTag() {
        val tag = Regex("""\((?:V|N|ADJ|noun|verb|adj|adjective)\)""", RegexOption.IGNORE_CASE)
        for (g in runBlocking { repo.ensureGlosses() }.values) {
            for (text in listOf(g.primary, g.definition.orEmpty()) + g.senses) assertFalse("${g.id}: $text", tag.containsMatchIn(text))
        }
        assertEquals("hid; has hidden; concealed", gloss("abscondit").definition)
        assertEquals("conception; conceptions; pregnancy", gloss("conceptus").definition)
        assertEquals("adornment; array; ornament; host", gloss("ornatus").definition)
        assertEquals("sin", gloss("peccatum").primary)
    }

    @Test
    fun theElevenGenesisProbableEntriesSaySo() {
        val used = repo.chaptersFor("Gen").flatMap { it.verseIds }.flatMap { repo.verse(it)!!.words }.map { it.glossId }.toSet()
        val all = runBlocking { repo.ensureGlosses() }.values.filter { it.note?.startsWith("Probable") == true }
        assertEquals(35, all.size)
        val probable = all.filter { it.id in used }
        assertEquals(11, probable.size)
        assertTrue(probable.all { it.note == "Probable sense." })
        assertNotNull(probable.firstOrNull { it.id == "curated:accingetur" })
    }
}
