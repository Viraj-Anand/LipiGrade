"""Unicode-native script definitions, akshara segmentation, and sentence/word tokenization
for 10 Indian languages across 8 Brahmi-derived scripts:
Hindi (hi), Marathi (mr), Bengali (bn), Gujarati (gu), Punjabi (pa),
Odia (or), Tamil (ta), Telugu (te), Kannada (kn), and Malayalam (ml).
"""

from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata


@dataclass(frozen=True)
class ScriptSpec:
    """Unicode character classes for a Brahmi-derived Indic script."""

    name: str
    block_start: int
    block_end: int
    independent_vowels: frozenset[str]
    consonants: frozenset[str]
    matras: frozenset[str]
    long_matras: frozenset[str]
    long_vowels: frozenset[str]
    virama: str
    nukta: str | None
    modifiers: frozenset[str]  # anusvara, visarga, chandrabindu, aytham, addak/tippi
    special_consonants: frozenset[str]  # standalone dead consonants (e.g. Bengali ৎ, Malayalam chillus)
    uses_ligature_conjuncts: bool = True

    def in_script(self, ch: str) -> bool:
        cp = ord(ch)
        return self.block_start <= cp <= self.block_end


def _cp_set(*ranges_or_codes: int | tuple[int, int]) -> frozenset[str]:
    chars: list[str] = []
    for item in ranges_or_codes:
        if isinstance(item, tuple):
            start, end = item
            chars.extend(chr(c) for c in range(start, end + 1))
        else:
            chars.append(chr(item))
    return frozenset(chars)


DEVANAGARI_SPEC = ScriptSpec(
    name="devanagari",
    block_start=0x0900,
    block_end=0x097F,
    independent_vowels=_cp_set((0x0904, 0x0914), 0x0960, 0x0961, (0x0972, 0x0977)),
    consonants=_cp_set((0x0915, 0x0939), (0x0958, 0x095F), (0x0978, 0x097F)),
    matras=_cp_set(0x093A, 0x093B, (0x093E, 0x094C), 0x094E, 0x094F, (0x0955, 0x0957), 0x0962, 0x0963),
    long_matras=_cp_set(0x093E, 0x0940, 0x0942, 0x0943, 0x0944, 0x0947, 0x0948, 0x094B, 0x094C, 0x094F),
    long_vowels=_cp_set(0x0906, 0x0908, 0x090A, 0x090E, 0x090F, 0x0910, 0x0912, 0x0913, 0x0914, 0x0960),
    virama="\u094D",
    nukta="\u093C",
    modifiers=_cp_set(0x0900, 0x0901, 0x0902, 0x0903, 0x093D),
    special_consonants=frozenset(),
    uses_ligature_conjuncts=True,
)

BENGALI_SPEC = ScriptSpec(
    name="bengali",
    block_start=0x0980,
    block_end=0x09FF,
    independent_vowels=_cp_set((0x0985, 0x098C), 0x098F, 0x0990, 0x0993, 0x0994, 0x09E0, 0x09E1),
    consonants=_cp_set((0x0995, 0x09B9), 0x09DC, 0x09DD, 0x09DF, 0x09F0, 0x09F1),
    matras=_cp_set((0x09BE, 0x09C4), 0x09C7, 0x09C8, 0x09CB, 0x09CC, 0x09D7, 0x09E2, 0x09E3),
    long_matras=_cp_set(0x09BE, 0x09C0, 0x09C2, 0x09C3, 0x09C4, 0x09C7, 0x09C8, 0x09CB, 0x09CC),
    long_vowels=_cp_set(0x0986, 0x0988, 0x098A, 0x098B, 0x098F, 0x0990, 0x0993, 0x0994, 0x09E0),
    virama="\u09CD",
    nukta="\u09BC",
    modifiers=_cp_set(0x0981, 0x0982, 0x0983),
    special_consonants=_cp_set(0x09CE),  # Khanda Ta (ৎ)
    uses_ligature_conjuncts=True,
)

GURMUKHI_SPEC = ScriptSpec(
    name="gurmukhi",
    block_start=0x0A00,
    block_end=0x0A7F,
    independent_vowels=_cp_set((0x0A05, 0x0A0A), 0x0A0F, 0x0A10, 0x0A13, 0x0A14),
    consonants=_cp_set((0x0A15, 0x0A39), (0x0A59, 0x0A5E), 0x0A72, 0x0A73),
    matras=_cp_set((0x0A3E, 0x0A42), 0x0A47, 0x0A48, 0x0A4B, 0x0A4C),
    long_matras=_cp_set(0x0A3E, 0x0A40, 0x0A42, 0x0A47, 0x0A48, 0x0A4B, 0x0A4C),
    long_vowels=_cp_set(0x0A06, 0x0A08, 0x0A0A, 0x0A0F, 0x0A10, 0x0A13, 0x0A14),
    virama="\u0A4D",
    nukta="\u0A3C",
    modifiers=_cp_set(0x0A01, 0x0A02, 0x0A03, 0x0A70, 0x0A71),  # Bindi, Tippi, Addak
    special_consonants=frozenset(),
    uses_ligature_conjuncts=True,
)

GUJARATI_SPEC = ScriptSpec(
    name="gujarati",
    block_start=0x0A80,
    block_end=0x0AFF,
    independent_vowels=_cp_set((0x0A85, 0x0A8D), (0x0A8F, 0x0A91), 0x0A93, 0x0A94, 0x0AE0, 0x0AE1),
    consonants=_cp_set((0x0A95, 0x0AB9), 0x0AF9),
    matras=_cp_set((0x0ABE, 0x0AC5), (0x0AC7, 0x0AC9), 0x0ACB, 0x0ACC, 0x0AE2, 0x0AE3),
    long_matras=_cp_set(0x0ABE, 0x0AC0, 0x0AC2, 0x0AC3, 0x0AC4, 0x0AC7, 0x0AC8, 0x0ACB, 0x0ACC),
    long_vowels=_cp_set(0x0A86, 0x0A88, 0x0A8A, 0x0A8B, 0x0A8F, 0x0A90, 0x0A93, 0x0A94, 0x0AE0),
    virama="\u0ACD",
    nukta="\u0ABC",
    modifiers=_cp_set(0x0A81, 0x0A82, 0x0A83, 0x0ABD),
    special_consonants=frozenset(),
    uses_ligature_conjuncts=True,
)

ODIA_SPEC = ScriptSpec(
    name="odia",
    block_start=0x0B00,
    block_end=0x0B7F,
    independent_vowels=_cp_set((0x0B05, 0x0B0C), 0x0B0F, 0x0B10, 0x0B13, 0x0B14, 0x0B60, 0x0B61),
    consonants=_cp_set((0x0B15, 0x0B39), 0x0B5C, 0x0B5D, 0x0B5F, 0x0B71),
    matras=_cp_set((0x0B3E, 0x0B44), 0x0B47, 0x0B48, 0x0B4B, 0x0B4C, 0x0B56, 0x0B57, 0x0B62, 0x0B63),
    long_matras=_cp_set(0x0B3E, 0x0B40, 0x0B42, 0x0B43, 0x0B44, 0x0B47, 0x0B48, 0x0B4B, 0x0B4C),
    long_vowels=_cp_set(0x0B06, 0x0B08, 0x0B0A, 0x0B0B, 0x0B0F, 0x0B10, 0x0B13, 0x0B14, 0x0B60),
    virama="\u0B4D",
    nukta="\u0B3C",
    modifiers=_cp_set(0x0B01, 0x0B02, 0x0B03, 0x0B3D),
    special_consonants=frozenset(),
    uses_ligature_conjuncts=True,
)

TAMIL_SPEC = ScriptSpec(
    name="tamil",
    block_start=0x0B80,
    block_end=0x0BFF,
    independent_vowels=_cp_set((0x0B85, 0x0B8A), (0x0B8E, 0x0B90), (0x0B92, 0x0B94)),
    consonants=_cp_set((0x0B95, 0x0BB9)),
    matras=_cp_set((0x0BBE, 0x0BC2), (0x0BC6, 0x0BC8), (0x0BCA, 0x0BCC), 0x0BD7),
    long_matras=_cp_set(0x0BBE, 0x0BC0, 0x0BC2, 0x0BC7, 0x0BC8, 0x0BCB, 0x0BCC),
    long_vowels=_cp_set(0x0B86, 0x0B88, 0x0B8A, 0x0B8F, 0x0B90, 0x0B93, 0x0B94),
    virama="\u0BCD",  # Pulli
    nukta=None,
    modifiers=_cp_set(0x0B82, 0x0B83),  # Anusvara, Aytham (ஃ)
    special_consonants=frozenset(),
    uses_ligature_conjuncts=False,  # Tamil renders dead consonants explicitly with pulli
)

TELUGU_SPEC = ScriptSpec(
    name="telugu",
    block_start=0x0C00,
    block_end=0x0C7F,
    independent_vowels=_cp_set((0x0C05, 0x0C14), 0x0C60, 0x0C61),
    consonants=_cp_set((0x0C15, 0x0C39), (0x0C58, 0x0C5A)),
    matras=_cp_set((0x0C3E, 0x0C44), (0x0C46, 0x0C48), (0x0C4A, 0x0C4C), 0x0C55, 0x0C56, 0x0C62, 0x0C63),
    long_matras=_cp_set(0x0C3E, 0x0C40, 0x0C42, 0x0C43, 0x0C44, 0x0C47, 0x0C48, 0x0C4B, 0x0C4C),
    long_vowels=_cp_set(0x0C06, 0x0C08, 0x0C0A, 0x0C0B, 0x0C0F, 0x0C10, 0x0C13, 0x0C14, 0x0C60),
    virama="\u0C4D",
    nukta="\u0C3C",
    modifiers=_cp_set((0x0C00, 0x0C04), 0x0C3D),
    special_consonants=frozenset(),
    uses_ligature_conjuncts=True,
)

KANNADA_SPEC = ScriptSpec(
    name="kannada",
    block_start=0x0C80,
    block_end=0x0CFF,
    independent_vowels=_cp_set((0x0C85, 0x0C94), 0x0CE0, 0x0CE1),
    consonants=_cp_set((0x0C95, 0x0CB9), 0x0CDD, 0x0CDE),
    matras=_cp_set((0x0CBE, 0x0CC4), (0x0CC6, 0x0CC8), (0x0CCA, 0x0CCC), 0x0CD5, 0x0CD6, 0x0CE2, 0x0CE3),
    long_matras=_cp_set(0x0CBE, 0x0CC0, 0x0CC2, 0x0CC3, 0x0CC4, 0x0CC7, 0x0CC8, 0x0CCB, 0x0CCC, 0x0CD5, 0x0CD6),
    long_vowels=_cp_set(0x0C86, 0x0C88, 0x0C8A, 0x0C8B, 0x0C8F, 0x0C90, 0x0C93, 0x0C94, 0x0CE0),
    virama="\u0CCD",
    nukta="\u0CBC",
    modifiers=_cp_set((0x0C80, 0x0C84), 0x0CBD),
    special_consonants=frozenset(),
    uses_ligature_conjuncts=True,
)

MALAYALAM_SPEC = ScriptSpec(
    name="malayalam",
    block_start=0x0D00,
    block_end=0x0D7F,
    independent_vowels=_cp_set((0x0D05, 0x0D14), 0x0D60, 0x0D61),
    consonants=_cp_set((0x0D15, 0x0D3A)),
    matras=_cp_set((0x0D3E, 0x0D44), (0x0D46, 0x0D48), (0x0D4A, 0x0D4C), 0x0D57, 0x0D62, 0x0D63),
    long_matras=_cp_set(0x0D3E, 0x0D40, 0x0D42, 0x0D43, 0x0D44, 0x0D47, 0x0D48, 0x0D4B, 0x0D4C, 0x0D57),
    long_vowels=_cp_set(0x0D06, 0x0D08, 0x0D0A, 0x0D0B, 0x0D0F, 0x0D10, 0x0D13, 0x0D14, 0x0D60),
    virama="\u0D4D",
    nukta=None,
    modifiers=_cp_set((0x0D00, 0x0D04), 0x0D3D),
    special_consonants=_cp_set((0x0D7A, 0x0D7F), 0x0D4E),  # Chillu letters ൺ..ൿ and dot reph ൎ
    uses_ligature_conjuncts=True,
)


SUPPORTED_LANGUAGES: dict[str, ScriptSpec] = {
    "hi": DEVANAGARI_SPEC,
    "mr": DEVANAGARI_SPEC,
    "bn": BENGALI_SPEC,
    "gu": GUJARATI_SPEC,
    "pa": GURMUKHI_SPEC,
    "or": ODIA_SPEC,
    "ta": TAMIL_SPEC,
    "te": TELUGU_SPEC,
    "kn": KANNADA_SPEC,
    "ml": MALAYALAM_SPEC,
}

LANGUAGE_NAMES: dict[str, str] = {
    "hi": "Hindi",
    "mr": "Marathi",
    "bn": "Bengali",
    "gu": "Gujarati",
    "pa": "Punjabi",
    "or": "Odia",
    "ta": "Tamil",
    "te": "Telugu",
    "kn": "Kannada",
    "ml": "Malayalam",
}

LANGUAGE_FAMILIES: dict[str, str] = {
    "hi": "indo_aryan",
    "mr": "indo_aryan",
    "bn": "indo_aryan",
    "gu": "indo_aryan",
    "pa": "indo_aryan",
    "or": "indo_aryan",
    "ta": "dravidian",
    "te": "dravidian",
    "kn": "dravidian",
    "ml": "dravidian",
}

_SENTENCE_SPLIT_RE = re.compile(r"[।\u0964\u0965.!?]+")
_CLAUSE_PUNCT_RE = re.compile(r"[,;:\-\u2013\u2014()]")
_ZWJ_ZWNJ_RE = re.compile(r"[\u200C\u200D]")


def normalize_text(text: str) -> str:
    """Apply NFC normalization and collapse whitespace while preserving Indic ZWJ/ZWNJ inside tokens."""
    text = unicodedata.normalize("NFC", text or "")
    text = re.sub(r"\s+", " ", text).strip()
    return text


def split_sentences(text: str) -> list[str]:
    """Split Indic text into non-empty sentences on danda, double danda, and Latin sentence punctuation."""
    norm = normalize_text(text)
    if not norm:
        return []
    parts = [p.strip() for p in _SENTENCE_SPLIT_RE.split(norm)]
    return [p for p in parts if p and any(not unicodedata.category(c).startswith("P") for c in p)]


def count_clause_punctuation(text: str) -> int:
    """Count intra-sentence clause delimiters (commas, semicolons, colons, dashes, parens)."""
    return len(_CLAUSE_PUNCT_RE.findall(normalize_text(text)))


def tokenize_words(text: str, spec: ScriptSpec) -> list[str]:
    """Extract words containing at least one alphabetic letter from the target script."""
    norm = normalize_text(text)
    tokens: list[str] = []
    for raw in norm.split():
        cleaned = raw.strip(".,!?;:\"'`()[]{}«»“”‘’—–-…।\u0964\u0965/•·|*\u200b\u2022\u00b7")
        if not cleaned:
            continue
        if any(spec.in_script(ch) and not unicodedata.category(ch).startswith("N") for ch in cleaned):
            tokens.append(cleaned)
    return tokens


@dataclass(frozen=True)
class WordStats:
    """Script-native orthographic and syllable breakdown for a single word."""

    word: str
    akshara_count: int
    syllable_count: int
    char_count: int
    conjunct_count: int
    coda_virama_count: int
    matra_count: int
    heavy_matra_count: int
    heavy_syllable_count: int
    modifier_count: int


def analyze_word(word: str, spec: ScriptSpec) -> WordStats:
    """Segment a word into orthographic aksharas, prosodic syllables, conjuncts, and matras."""
    clean = _ZWJ_ZWNJ_RE.sub("", unicodedata.normalize("NFC", word))
    n = len(clean)
    i = 0

    akshara_count = 0
    syllable_count = 0
    conjunct_count = 0
    coda_virama_count = 0
    matra_count = 0
    heavy_matra_count = 0
    heavy_syllable_count = 0
    modifier_count = 0
    script_chars = 0

    for ch in clean:
        if spec.in_script(ch) and not unicodedata.category(ch).startswith("N"):
            script_chars += 1

    while i < n:
        ch = clean[i]

        if ch in spec.independent_vowels:
            akshara_count += 1
            syllable_count += 1
            is_heavy = ch in spec.long_vowels
            i += 1
            while i < n and (clean[i] in spec.modifiers or clean[i] == spec.nukta):
                if clean[i] in spec.modifiers:
                    modifier_count += 1
                    is_heavy = True
                i += 1
            if is_heavy:
                heavy_syllable_count += 1
            continue

        if ch in spec.special_consonants:
            akshara_count += 1
            coda_virama_count += 1
            if syllable_count == 0:
                syllable_count = 1
            i += 1
            continue

        if ch in spec.consonants:
            cluster_consonants = 1
            has_coda_virama = False
            i += 1
            if i < n and clean[i] == spec.nukta:
                i += 1

            if spec.uses_ligature_conjuncts:
                while i < n and clean[i] == spec.virama:
                    if i + 1 < n and clean[i + 1] in spec.consonants:
                        conjunct_count += 1
                        cluster_consonants += 1
                        i += 2
                        if i < n and clean[i] == spec.nukta:
                            i += 1
                    else:
                        has_coda_virama = True
                        coda_virama_count += 1
                        i += 1
                        break
            else:
                if i < n and clean[i] == spec.virama:
                    has_coda_virama = True
                    coda_virama_count += 1
                    i += 1
                    if i < n and clean[i] in spec.consonants:
                        conjunct_count += 1

            is_heavy = cluster_consonants > 1 or has_coda_virama
            while i < n and clean[i] in spec.matras:
                matra = clean[i]
                matra_count += 1
                if matra in spec.long_matras:
                    heavy_matra_count += 1
                    is_heavy = True
                i += 1

            while i < n and clean[i] in spec.modifiers:
                modifier_count += 1
                is_heavy = True
                i += 1

            akshara_count += 1
            if has_coda_virama:
                if syllable_count == 0:
                    syllable_count = 1
                heavy_syllable_count = max(heavy_syllable_count, 1)
            else:
                syllable_count += 1
                if is_heavy:
                    heavy_syllable_count += 1
            continue

        if ch in spec.matras:
            matra_count += 1
            if ch in spec.long_matras:
                heavy_matra_count += 1
        elif ch in spec.modifiers:
            modifier_count += 1
        i += 1

    return WordStats(
        word=clean,
        akshara_count=max(akshara_count, 1 if script_chars > 0 else 0),
        syllable_count=max(syllable_count, 1 if script_chars > 0 else 0),
        char_count=script_chars if script_chars > 0 else len(clean),
        conjunct_count=conjunct_count,
        coda_virama_count=coda_virama_count,
        matra_count=matra_count,
        heavy_matra_count=heavy_matra_count,
        heavy_syllable_count=heavy_syllable_count,
        modifier_count=modifier_count,
    )


@dataclass(frozen=True)
class TextAnalysis:
    """Aggregated structural statistics for an Indic text passage."""

    language: str
    script_name: str
    sentences: list[str]
    words: list[WordStats]
    sentence_word_counts: list[int]
    clause_punct_count: int
    script_purity: float
    total_chars: int
    total_script_chars: int
    sentence_count: int
    word_count: int
    akshara_count: int
    syllable_count: int
    conjunct_count: int
    coda_virama_count: int
    matra_count: int
    heavy_matra_count: int
    heavy_syllable_count: int
    modifier_count: int


def analyze_text(text: str, language: str = "hi") -> TextAnalysis:
    """Analyze an Indic passage into sentences, tokenized words, and script-native counts."""
    if language not in SUPPORTED_LANGUAGES:
        supported = ", ".join(sorted(SUPPORTED_LANGUAGES))
        raise ValueError(f"Unsupported language {language!r}. Supported: {supported}")

    spec = SUPPORTED_LANGUAGES[language]
    norm = normalize_text(text)
    sentences = split_sentences(norm)
    sent_word_counts = [len(tokenize_words(s, spec)) for s in sentences]
    raw_words = tokenize_words(norm, spec)
    word_stats = [analyze_word(w, spec) for w in raw_words]

    non_ws_chars = [c for c in norm if not c.isspace() and not unicodedata.category(c).startswith("P")]
    script_chars = [c for c in non_ws_chars if spec.in_script(c)]
    purity = (len(script_chars) / len(non_ws_chars)) if non_ws_chars else 0.0

    return TextAnalysis(
        language=language,
        script_name=spec.name,
        sentences=sentences,
        words=word_stats,
        sentence_word_counts=sent_word_counts,
        clause_punct_count=count_clause_punctuation(norm),
        script_purity=purity,
        total_chars=len(non_ws_chars),
        total_script_chars=len(script_chars),
        sentence_count=len(sentences),
        word_count=len(word_stats),
        akshara_count=sum(w.akshara_count for w in word_stats),
        syllable_count=sum(w.syllable_count for w in word_stats),
        conjunct_count=sum(w.conjunct_count for w in word_stats),
        coda_virama_count=sum(w.coda_virama_count for w in word_stats),
        matra_count=sum(w.matra_count for w in word_stats),
        heavy_matra_count=sum(w.heavy_matra_count for w in word_stats),
        heavy_syllable_count=sum(w.heavy_syllable_count for w in word_stats),
        modifier_count=sum(w.modifier_count for w in word_stats),
    )
