import unittest

from indicread.scripts import analyze_text, analyze_word, split_sentences, tokenize_words, SUPPORTED_LANGUAGES


class TestScripts(unittest.TestCase):
    def test_sentence_splitting_danda_and_latin_punct(self):
        text = "रानी स्कूल गई। वह बहुत खुश थी! क्या उसने नए दोस्त बनाए?"
        sents = split_sentences(text)
        self.assertEqual(len(sents), 3)

    def test_devanagari_conjunct_vs_simple(self):
        simple = analyze_word("कमल", SUPPORTED_LANGUAGES["hi"])
        self.assertEqual(simple.akshara_count, 3)
        self.assertEqual(simple.conjunct_count, 0)

        tatsam = analyze_word("संविधान", SUPPORTED_LANGUAGES["hi"])
        self.assertEqual(tatsam.conjunct_count, 0)  # anusvara + matras
        self.assertGreaterEqual(tatsam.heavy_syllable_count, 2)

        conjunct = analyze_word("प्रस्तावना", SUPPORTED_LANGUAGES["hi"])
        # प्र (1 conjunct), स्त (1 conjunct) -> 2 conjunct links
        self.assertEqual(conjunct.conjunct_count, 2)
        self.assertEqual(conjunct.akshara_count, 4)

    def test_marathi_eyelash_ra_zwj(self):
        # र्‍य (र + ् + ZWJ + य) should segment cleanly as a conjunct
        res = analyze_word("सूर्‍य", SUPPORTED_LANGUAGES["mr"])
        self.assertEqual(res.akshara_count, 2)
        self.assertEqual(res.conjunct_count, 1)

    def test_bengali_khanda_ta_and_conjunct(self):
        res = analyze_word("হঠাৎ", SUPPORTED_LANGUAGES["bn"])
        self.assertGreaterEqual(res.coda_virama_count, 1)

        conj = analyze_word("বিজ্ঞান", SUPPORTED_LANGUAGES["bn"])
        self.assertEqual(conj.conjunct_count, 1)
        self.assertEqual(conj.akshara_count, 3)

    def test_tamil_pulli_does_not_inflate_ligature_conjuncts(self):
        # தமிழ் has word-final pulli (ழ்); அம்மா has geminate ம் + மா
        tamil_word = analyze_word("தமிழ்", SUPPORTED_LANGUAGES["ta"])
        self.assertEqual(tamil_word.coda_virama_count, 1)
        self.assertEqual(tamil_word.conjunct_count, 0)

        analysis = analyze_text("அம்மா பள்ளிக்கு சென்றார். நான் மகிழ்ச்சியாக இருந்தேன்.", language="ta")
        self.assertEqual(analysis.sentence_count, 2)
        self.assertGreater(analysis.script_purity, 0.95)
        self.assertGreater(analysis.coda_virama_count, 0)

    def test_unicode_paragraph_separator_and_nfc(self):
        # Ensure \u2029 (seen in pb-source files) is normalized cleanly
        text = "हिरण दौड़ रहा था।\u2029वह नाला कूद गया।"
        analysis = analyze_text(text, language="hi")
        self.assertEqual(analysis.sentence_count, 2)
        self.assertEqual(analysis.word_count, 8)

    def test_gujarati_punjabi_odia_telugu_kannada_malayalam(self):
        samples = {
            "gu": ("ગુજરાતી ભાષા સુંદર છે. આપણે પુસ્તક વાંચીએ છીએ.", "પુસ્તક", 1),
            "pa": ("ਪੰਜਾਬੀ ਭਾਸ਼ਾ ਬਹੁਤ ਮਿੱਠੀ ਹੈ। ਪ੍ਰਗਤੀ ਅਤੇ ਸਿੱਖਿਆ ਜ਼ਰੂਰੀ ਹਨ।", "ਪ੍ਰਗਤੀ", 1),
            "or": ("ଓଡ଼ିଆ ଭାଷା ସୁନ୍ଦର ଅଟେ। ପିଲାମାନେ ବିଦ୍ୟାଳୟକୁ ଯାଆନ୍ତି।", "ବିଦ୍ୟାଳୟକୁ", 1),
            "te": ("తెలుగు భాష చాలా మధురమైనది. విద్యార్థులు పుస్తకాలు చదువుతున్నారు.", "పుస్తకాలు", 1),
            "kn": ("ಕನ್ನಡ ಭಾಷೆ ಸುಂದರವಾಗಿದೆ. ಮಕ್ಕಳು ಶಾಲೆಗೆ ಹೋಗುತ್ತಾರೆ.", "ಶಾಲೆಗೆ", 0),
            "ml": ("മലയാളം ഭാഷ സുന്ദരമാണ്. കുട്ടികൾ വിദ്യാലയത്തിൽ പോകുന്നു.", "വിദ്യാലയത്തിൽ", 1),
        }
        for lang, (sent, probe_word, min_conj) in samples.items():
            analysis = analyze_text(sent, language=lang)
            self.assertEqual(analysis.sentence_count, 2, msg=lang)
            self.assertGreater(analysis.script_purity, 0.90, msg=lang)
            w = analyze_word(probe_word, SUPPORTED_LANGUAGES[lang])
            self.assertGreaterEqual(w.conjunct_count, min_conj, msg=lang)

        # Malayalam chillu letters (ൾ, ൽ, ൻ, ർ, ൺ) count as dead-consonant codas
        chillu = analyze_word("കുട്ടികൾ", SUPPORTED_LANGUAGES["ml"])
        self.assertGreaterEqual(chillu.coda_virama_count, 1)

    def test_indic_digits_excluded_from_word_tokens(self):
        # Gujarati / Devanagari digits alone should not become alphabetic word tokens
        res = analyze_text("૨૦૨૬ વર્ષમાં ૩ પુસ્તકો વાંચ્યા.", language="gu")
        self.assertEqual(res.word_count, 3)

    def test_unsupported_language_raises(self):
        with self.assertRaises(ValueError):
            analyze_text("hello", language="xx")

    def test_tokenize_strips_bullets_pipes_zwsp(self):
        toks = tokenize_words("•रानी | *स्कूल* ·गई\u200b \u2022", SUPPORTED_LANGUAGES["hi"])
        self.assertEqual(toks, ["रानी", "स्कूल", "गई"])

    def test_tokenize_keeps_internal_zwj_zwnj(self):
        toks = tokenize_words("•क\u200dष•", SUPPORTED_LANGUAGES["hi"])
        self.assertEqual(toks, ["क\u200dष"])


if __name__ == "__main__":
    unittest.main()
