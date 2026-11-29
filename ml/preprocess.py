"""Deterministic text preprocessing, typo normalization, and negation tagging."""

from __future__ import annotations

import difflib
import re
import unicodedata
from dataclasses import dataclass, field
from typing import Iterable

# Contraction & informal shorthand expansions (lowercased keys)
CONTRACTIONS: dict[str, str] = {
    "can't": "cannot",
    "cant": "cannot",
    "won't": "will not",
    "wont": "will not",
    "shan't": "shall not",
    "don't": "do not",
    "dont": "do not",
    "doesn't": "does not",
    "doesnt": "does not",
    "didn't": "did not",
    "didnt": "did not",
    "isn't": "is not",
    "isnt": "is not",
    "aren't": "are not",
    "arent": "are not",
    "wasn't": "was not",
    "wasnt": "was not",
    "weren't": "were not",
    "werent": "were not",
    "haven't": "have not",
    "havent": "have not",
    "hasn't": "has not",
    "hasnt": "has not",
    "hadn't": "had not",
    "hadnt": "had not",
    "couldn't": "could not",
    "couldnt": "could not",
    "wouldn't": "would not",
    "wouldnt": "would not",
    "shouldn't": "should not",
    "shouldnt": "should not",
    "mustn't": "must not",
    "ain't": "am not",
    "aint": "am not",
    "i'm": "i am",
    "im": "i am",
    "i've": "i have",
    "ive": "i have",
    "i'll": "i will",
    "i'd": "i would",
    "you're": "you are",
    "youre": "you are",
    "you've": "you have",
    "you'll": "you will",
    "we're": "we are",
    "they're": "they are",
    "it's": "it is",
    "that's": "that is",
    "there's": "there is",
    "what's": "what is",
    "who's": "who is",
    "let's": "let us",
    "idk": "i do not know",
    "tbh": "to be honest",
}

NEGATION_WORDS = frozenset(
    {
        "not",
        "no",
        "never",
        "neither",
        "nor",
        "without",
        "hardly",
        "barely",
        "scarcely",
        "nothing",
        "none",
        "cannot",
    }
)

CLAUSE_BREAK_TOKENS = frozenset({".", ",", "!", "?", ";", ":", "but", "however", "yet", "though", "although"})

FILLER_WORDS = frozenset(
    {
        "i",
        "me",
        "my",
        "myself",
        "we",
        "our",
        "you",
        "your",
        "he",
        "she",
        "it",
        "its",
        "they",
        "them",
        "their",
        "this",
        "that",
        "these",
        "those",
        "am",
        "is",
        "are",
        "was",
        "were",
        "be",
        "been",
        "being",
        "do",
        "does",
        "did",
        "have",
        "has",
        "had",
        "will",
        "would",
        "could",
        "should",
        "can",
        "may",
        "might",
        "a",
        "an",
        "the",
        "and",
        "or",
        "to",
        "of",
        "in",
        "on",
        "at",
        "for",
        "with",
        "from",
        "by",
        "about",
        "as",
        "so",
        "very",
        "really",
        "just",
        "right",
        "now",
        "today",
        "still",
        "also",
        "anymore",
        "actually",
        "pretty",
        "all",
    }
)

# Curated core lexicon of valid emotional & everyday words so typo correction
# never alters valid words and can reliably correct misspelled emotional terms.
CORE_EMOTION_LEXICON = frozenset(
    {
        # happy / positive
        "happy", "happiness", "joy", "joyful", "cheerful", "excited", "exciting",
        "optimistic", "wonderful", "amazing", "energized", "smiling", "smile",
        "laughing", "laugh", "grateful", "thankful", "blessed", "delighted",
        "thrilled", "content", "peaceful", "pleasant", "bright", "great",
        "fantastic", "awesome", "proud", "hopeful", "relieved", "glad",
        "enjoying", "enjoy", "celebrate", "sunshine", "morning", "friends",
        # love / affection
        "love", "loving", "loved", "adore", "adoring", "cherish", "affection",
        "care", "caring", "deeply", "connected", "safe", "warmth", "heart",
        "precious", "devoted", "kindness", "compassion", "supportive", "close",
        "hug", "kiss", "trust", "appreciate", "perfect", "together", "family",
        # sad / grief
        "sad", "sadness", "crying", "cry", "tears", "lonely", "alone",
        "abandoned", "helpless", "down", "heavy", "heartbroken", "hurt",
        "hurting", "grief", "sorrow", "miserable", "unhappy", "disappointed",
        "gloomy", "missing", "miss", "isolated", "rejected", "lost", "broken",
        # depressed / exhaustion / hopelessness
        "depressed", "depression", "hopeless", "pointless", "worthless",
        "numb", "empty", "emptiness", "exhausted", "exhausting", "drained",
        "overwhelmed", "overwhelming", "disconnected", "dark", "pain",
        "suffering", "tired", "fatigue", "motivated", "motivation", "energy",
        "giving", "helplessness", "despair", "meaningless", "burned", "burnout",
        # anxious / fear / worry
        "anxious", "anxiety", "worried", "worrying", "worry", "scared",
        "afraid", "fear", "fearful", "nervous", "panicking", "panic",
        "restless", "uneasy", "overthinking", "racing", "tense", "tension",
        "stressed", "stress", "stressful", "dread", "terrified", "uncertain",
        "unease", "breathless", "shaking", "edge", "jittery", "paranoid",
        # angry / frustration
        "angry", "anger", "furious", "fuming", "mad", "irritated",
        "frustrated", "frustrating", "annoyed", "annoying", "resentful",
        "hate", "hating", "screaming", "explode", "temper", "patience",
        "pissed", "outraged", "hostile", "bitter", "unfair", "rage", "livid",
        # neutral / ordinary
        "neutral", "okay", "alright", "fine", "normal", "ordinary", "plain",
        "average", "bland", "neither", "nothing", "special", "usual",
        "routine", "calm", "steady", "coasting", "motions", "quiet",
        "moderate", "manageable", "regular", "balanced", "indifferent",
        # general descriptors
        "feeling", "feel", "feels", "felt", "thoughts", "thinking", "mind",
        "mood", "everything", "anything", "something", "someone", "everyone",
        "nobody", "tomorrow", "yesterday", "morning", "night", "sleep",
        "work", "school", "study", "house", "weather", "table", "chair",
        "water", "lunch", "dinner", "walk", "walking", "reading", "book",
    }
)

# Common typo mappings that edit-distance alone might miss or mis-map
COMMON_TYPOS: dict[str, str] = {
    "anxius": "anxious",
    "anxios": "anxious",
    "anxous": "anxious",
    "anxitey": "anxiety",
    "depresed": "depressed",
    "deppressed": "depressed",
    "depressd": "depressed",
    "depresion": "depression",
    "happpy": "happy",
    "hapy": "happy",
    "happi": "happy",
    "sadnes": "sadness",
    "sadd": "sad",
    "lonley": "lonely",
    "lonly": "lonely",
    "woried": "worried",
    "worying": "worrying",
    "worryng": "worrying",
    "frustated": "frustrated",
    "frustratd": "frustrated",
    "furius": "furious",
    "angri": "angry",
    "angery": "angry",
    "exhaustd": "exhausted",
    "exhaused": "exhausted",
    "overwhlemed": "overwhelmed",
    "overwelmed": "overwhelmed",
    "hopeles": "hopeless",
    "pointles": "pointless",
    "gratefull": "grateful",
    "gratful": "grateful",
    "scred": "scared",
    "nervus": "nervous",
    "nervious": "nervous",
    "stresed": "stressed",
    "stresful": "stressful",
    "terible": "terrible",
    "awfull": "awful",
    "luv": "love",
    "loove": "love",
    "okey": "okay",
    "ok": "okay",
    "alrite": "alright",
}

# Morphological root normalization so inflections share TF-IDF signal across folds/inputs
EMOTION_ROOT_MAP: dict[str, str] = {
    "happiness": "happy",
    "happily": "happy",
    "joyful": "joy",
    "cheerfully": "cheerful",
    "smiling": "smile",
    "smiled": "smile",
    "smiles": "smile",
    "laughing": "laugh",
    "laughed": "laugh",
    "laughs": "laugh",
    "enjoying": "enjoy",
    "enjoyed": "enjoy",
    "enjoys": "enjoy",
    "exciting": "excited",
    "loving": "love",
    "loved": "love",
    "loves": "love",
    "adoring": "adore",
    "adored": "adore",
    "caring": "care",
    "cared": "care",
    "cares": "care",
    "cherished": "cherish",
    "cherishing": "cherish",
    "appreciated": "appreciate",
    "appreciating": "appreciate",
    "sadness": "sad",
    "sadly": "sad",
    "crying": "cry",
    "cried": "cry",
    "cries": "cry",
    "tearful": "tears",
    "loneliness": "lonely",
    "hurting": "hurt",
    "hurts": "hurt",
    "grieving": "grief",
    "grieved": "grief",
    "depressed": "depress",
    "depression": "depress",
    "depressing": "depress",
    "exhausted": "exhaust",
    "exhausting": "exhaust",
    "exhaustion": "exhaust",
    "overwhelmed": "overwhelm",
    "overwhelming": "overwhelm",
    "emptiness": "empty",
    "hopelessness": "hopeless",
    "drained": "drain",
    "draining": "drain",
    "disconnected": "disconnect",
    "anxiety": "anxious",
    "anxiously": "anxious",
    "worried": "worry",
    "worrying": "worry",
    "worries": "worry",
    "overthinking": "overthink",
    "panicking": "panic",
    "panicked": "panic",
    "stressed": "stress",
    "stressful": "stress",
    "nervousness": "nervous",
    "nervously": "nervous",
    "tension": "tense",
    "racing": "race",
    "anger": "angry",
    "angrily": "angry",
    "fuming": "fume",
    "fumed": "fume",
    "frustrated": "frustrate",
    "frustrating": "frustrate",
    "frustration": "frustrate",
    "irritated": "irritate",
    "irritating": "irritate",
    "annoyed": "annoy",
    "annoying": "annoy",
    "screaming": "scream",
    "screamed": "scream",
    "hating": "hate",
    "hated": "hate",
    "hates": "hate",
}


@dataclass
class PreprocessingResult:
    """Structured output from preprocessing user text."""

    original_text: str
    cleaned_text: str
    model_text: str
    tokens: list[str] = field(default_factory=list)
    corrections: list[tuple[str, str]] = field(default_factory=list)
    negation_detected: bool = False


def sanitize_text(text: str) -> str:
    """Normalize unicode, smart quotes, URLs, and whitespace without altering meaning."""
    if not isinstance(text, str):
        return ""
    normalized = unicodedata.normalize("NFKC", text)
    replacements = {
        "’": "'",
        "‘": "'",
        "`": "'",
        "´": "'",
        "“": '"',
        "”": '"',
        "—": " ",
        "–": " ",
        "\u200b": "",
    }
    for src, dst in replacements.items():
        normalized = normalized.replace(src, dst)
    # Remove URLs and email addresses
    normalized = re.sub(r"https?://\S+|www\.\S+", " ", normalized)
    normalized = re.sub(r"\S+@\S+\.\S+", " ", normalized)
    # Strip @mentions and leading # on hashtags
    normalized = re.sub(r"@\w+", " ", normalized)
    normalized = re.sub(r"#(\w+)", r"\1", normalized)
    normalized = re.sub(r"\s+", " ", normalized).strip()
    return normalized


def _reduce_elongation(token: str) -> list[str]:
    """Generate candidate reductions for elongated words like 'happpppy' or 'sadddd'."""
    double_reduced = re.sub(r"(.)\1{2,}", r"\1\1", token)
    single_reduced = re.sub(r"(.)\1+", r"\1", token)
    candidates = [double_reduced]
    if single_reduced != double_reduced:
        candidates.append(single_reduced)
    return candidates


def _correct_token(
    token: str,
    known_vocab: frozenset[str],
) -> tuple[str, tuple[str, str] | None]:
    """Correct obvious misspellings safely against known emotional/English vocabulary."""
    if not token.isalpha() or len(token) <= 1:
        return token, None

    if token in COMMON_TYPOS:
        corrected = COMMON_TYPOS[token]
        return corrected, (token, corrected) if corrected != token else None

    if token in known_vocab or token in FILLER_WORDS or token in NEGATION_WORDS:
        return token, None

    # Handle elongated letters like 'sadddd' -> 'sad', 'happpppy' -> 'happy'
    if re.search(r"(.)\1{2,}", token):
        for candidate in _reduce_elongation(token):
            if candidate in COMMON_TYPOS:
                corrected = COMMON_TYPOS[candidate]
                return corrected, (token, corrected)
            if candidate in known_vocab:
                return candidate, (token, candidate)
        token_reduced = _reduce_elongation(token)[0]
    else:
        token_reduced = token

    # Only fuzzy-match longer tokens (>= 5 chars) with strict cutoff to avoid false positives
    if len(token_reduced) >= 5:
        matches = difflib.get_close_matches(token_reduced, CORE_EMOTION_LEXICON, n=1, cutoff=0.84)
        if matches:
            corrected = matches[0]
            return corrected, (token, corrected)

    if token_reduced != token:
        return token_reduced, (token, token_reduced)

    return token, None


def _expand_contractions(text: str) -> str:
    """Expand contractions and common informal shorthands."""
    tokens = re.findall(r"[a-zA-Z']+|[^\w\s]", text.lower())
    expanded: list[str] = []
    for tok in tokens:
        if tok in CONTRACTIONS:
            expanded.extend(CONTRACTIONS[tok].split())
        elif tok.endswith("'s") and len(tok) > 2:
            expanded.append(tok[:-2])
        else:
            expanded.append(tok)
    return " ".join(expanded)


def preprocess_text(
    text: str,
    extra_vocab: Iterable[str] | None = None,
) -> PreprocessingResult:
    """Clean text, normalize spelling, and apply clause-bounded negation tagging."""
    sanitized = sanitize_text(text)
    if not sanitized:
        return PreprocessingResult(original_text=text or "", cleaned_text="", model_text="")

    known_vocab = CORE_EMOTION_LEXICON if extra_vocab is None else CORE_EMOTION_LEXICON.union(extra_vocab)
    expanded = _expand_contractions(sanitized)
    raw_tokens = re.findall(r"[a-z]+|[.,!?;:]", expanded)

    cleaned_tokens: list[str] = []
    model_tokens: list[str] = []
    corrections: list[tuple[str, str]] = []
    negate_remaining = 0
    negation_detected = False

    for raw_tok in raw_tokens:
        if raw_tok in CLAUSE_BREAK_TOKENS:
            negate_remaining = 0
            if raw_tok in {"but", "however", "yet", "though", "although"}:
                cleaned_tokens.append(raw_tok)
                model_tokens.append(raw_tok)
            continue

        corrected, correction = _correct_token(raw_tok, known_vocab)
        if correction is not None:
            corrections.append(correction)

        cleaned_tokens.append(corrected)
        model_tok = EMOTION_ROOT_MAP.get(corrected, corrected)

        if model_tok in NEGATION_WORDS:
            negate_remaining = 2
            negation_detected = True
            model_tokens.append(model_tok)
            continue

        if negate_remaining > 0 and model_tok not in FILLER_WORDS:
            model_tokens.append(f"not_{model_tok}")
            negate_remaining -= 1
        else:
            model_tokens.append(model_tok)

    return PreprocessingResult(
        original_text=text,
        cleaned_text=" ".join(cleaned_tokens),
        model_text=" ".join(model_tokens),
        tokens=cleaned_tokens,
        corrections=corrections,
        negation_detected=negation_detected,
    )

