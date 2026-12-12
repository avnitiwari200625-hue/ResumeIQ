"""Module 2a - text cleaning, tokenisation and stop-word removal.

We deliberately use our own small tokenizer and stop-word list instead of
NLTK, so the project needs no extra data downloads and every step is easy to
explain.
"""
import re
import unicodedata
from functools import lru_cache

STOP_WORDS = frozenset(
    """
    a about above after again all also am an and any are as at be because been
    before being below between both but by can could did do does doing down
    during each few for from further had has have having he her here hers him
    his how i if in into is it its itself just me more most my no nor not of
    off on once only or other our out over own same she should so some such
    than that the their them then there these they this those through to too
    under until up very was we were what when where which while who whom why
    will with would you your yours e.g i.e etc using used use various
    including include per via within across among
    """.split()
)

# Common bullet glyphs, PLUS private-use characters (Word's Symbol-font bullets
# often arrive as U+F0B7 in extracted text) and stray control characters.
_BULLET_GLYPHS = re.compile(
    "[\u2022\u25cf\u25aa\u25a0\u25e6\u25cb\u27a2\u27a4\u25b6\u25ba\u25c6\u2756\u2714\u2713"
    "\ue000-\uf8ff\x00-\x08\x0b\x0c\x0e-\x1f\x7f]"
)
_TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9+#]*(?:\.[a-z0-9]+)*")


def clean_text(text: str) -> str:
    """Normalise raw PDF text into tidy lines.

    * unify unicode forms (e.g. ligatures)
    * turn every bullet glyph into a line that starts with "- "
    * remove blank lines and repeated spaces
    * re-attach a wrapped bullet continuation to its bullet
    """
    if not text:
        return ""
    text = unicodedata.normalize("NFKC", text).replace("\u00a0", " ").replace("\r", "\n")
    text = _BULLET_GLYPHS.sub("\n- ", text)
    text = re.sub(r"(?m)^[\u2013\u2014]\s+", "- ", text)      # en/em dash bullets
    text = re.sub(r"[^\S\n]+", " ", text)                      # collapse spaces/tabs

    cleaned, pending_bullet = [], False
    for raw in text.split("\n"):
        line = raw.strip()
        if not line:
            continue
        if line == "-":                       # the bullet glyph was alone on its line
            pending_bullet = True
            continue
        if pending_bullet and not line.startswith("- "):
            line = "- " + line
        pending_bullet = False
        cleaned.append(line)

    merged = []
    for line in cleaned:
        wrapped = merged and merged[-1].startswith("- ") and not line.startswith("- ") and line[0].islower()
        if wrapped:
            merged[-1] += " " + line
        else:
            merged.append(line)
    return "\n".join(merged)


def split_lines(text: str) -> list:
    return [ln.strip() for ln in text.split("\n") if ln.strip()]


def tokenize(text: str) -> list:
    """Lower-case the text and split it into word tokens.

    The pattern keeps tokens such as "c++", "c#" and "node.js" in one piece.
    """
    return _TOKEN_RE.findall(text.lower())


def preprocess(text: str, min_length: int = 2) -> list:
    """Tokenise, then drop stop words, very short tokens and pure numbers."""
    return [
        t for t in tokenize(text)
        if t not in STOP_WORDS and len(t) >= min_length and any(ch.isalpha() for ch in t)
    ]


@lru_cache(maxsize=1)
def load_spacy_model():
    """Return the spaCy English model, or None if spaCy/the model is missing.

    spaCy is optional: everything except Named Entity Recognition works
    without it.
    """
    try:
        import spacy
        return spacy.load("en_core_web_sm")
    except Exception:
        return None
