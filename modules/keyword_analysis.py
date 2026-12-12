"""Module 5 - keyword statistics, TF-IDF and Named Entity Recognition."""
import re
from collections import Counter

import pandas as pd
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer

from modules.resume_structure import _match_header
from modules.skill_extraction import all_skill_tokens
from modules.text_preprocessing import load_spacy_model, preprocess, split_lines

_CONTACT_HINTS = ("@", "http", "linkedin", "github.com", "www.")


def _is_contact_line(line: str) -> bool:
    lowered = line.lower()
    return any(h in lowered for h in _CONTACT_HINTS) or len(re.findall(r"\d", line)) >= 10


def _line_tokens(text: str, exclude_terms=()) -> list:
    """For every content line, its pre-processed tokens (empty lines dropped)."""
    exclude = {t.lower() for t in exclude_terms}
    rows = []
    for line in split_lines(text):
        if _is_contact_line(line):
            continue
        header, rest = _match_header(line)
        if header:                      # section headings are not content
            line = rest
        tokens = [t for t in preprocess(line) if t not in exclude]
        if tokens:
            rows.append(tokens)
    return rows


def tfidf_keywords(text: str, top_n: int = 15, exclude_terms=()) -> pd.DataFrame:
    """Rank words/phrases with TF-IDF, treating every resume LINE as a document.

    TF  (term frequency)      - how often the term occurs in a line
    IDF (inverse doc freq.)   - rarer across lines = more weight
    A term's final score is the sum of its TF-IDF values over all lines.
    """
    docs = [" ".join(tokens) for tokens in _line_tokens(text, exclude_terms)]
    if len(docs) < 2:
        return pd.DataFrame(columns=["keyword", "tfidf_score", "frequency"])
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), token_pattern=r"\S+")
    matrix = vectorizer.fit_transform(docs)
    scores = matrix.sum(axis=0).A1
    counts = CountVectorizer(ngram_range=(1, 2), token_pattern=r"\S+",
                             vocabulary=vectorizer.vocabulary_).fit_transform(docs).sum(axis=0).A1
    terms = vectorizer.get_feature_names_out()
    df = pd.DataFrame({"keyword": terms, "tfidf_score": scores.round(3), "frequency": counts.astype(int)})
    df = df.sort_values(["tfidf_score", "keyword"], ascending=[False, True]).head(top_n)
    return df.reset_index(drop=True)


def keyword_frequency(text: str, top_n: int = 15, exclude_terms=()) -> pd.DataFrame:
    counter = Counter(t for tokens in _line_tokens(text, exclude_terms) for t in tokens)
    rows = sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))[:top_n]
    return pd.DataFrame(rows, columns=["keyword", "count"])


def repeated_terms(text: str, min_count: int = 4, exclude_terms=()) -> pd.DataFrame:
    """Words used min_count+ times. Skill names are ignored (repeating
    'Python' is normal; repeating 'worked' is a style problem)."""
    skip = all_skill_tokens()
    counter = Counter(t for tokens in _line_tokens(text, exclude_terms) for t in tokens if t not in skip)
    rows = sorted(((w, c) for w, c in counter.items() if c >= min_count), key=lambda kv: (-kv[1], kv[0]))
    return pd.DataFrame(rows, columns=["word", "count"])


def extract_entities(text: str, labels=("ORG", "GPE", "DATE"), max_per_label: int = 8):
    """Named Entity Recognition with spaCy. Returns None if spaCy is missing."""
    nlp = load_spacy_model()
    if nlp is None:
        return None
    found = {label: [] for label in labels}
    for ent in nlp(text[:5000]).ents:
        value = ent.text.strip()
        if ent.label_ in found and value not in found[ent.label_] and len(found[ent.label_]) < max_per_label:
            found[ent.label_].append(value)
    return found


def content_observations(word_count, skills, tfidf_df, repeated_df, measurable_lines) -> list:
    notes = [f"The resume contains {word_count} words and {len(skills)} recognised skills."]
    if len(tfidf_df):
        top = ", ".join(tfidf_df["keyword"].head(5))
        notes.append(f"Highest-weighted keywords (TF-IDF): {top}.")
    if len(repeated_df):
        top = ", ".join(f"'{r.word}' ({r.count}x)" for r in repeated_df.head(3).itertuples())
        notes.append(f"Frequently repeated non-skill words: {top}. Consider varying your wording.")
    else:
        notes.append("No non-skill word is repeated excessively.")
    notes.append(f"{measurable_lines} bullet point(s) contain measurable results (numbers, %, amounts).")
    return notes
