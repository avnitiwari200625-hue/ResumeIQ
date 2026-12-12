"""Module 1b - contact details and section detection (rule/regex based)."""
import re

from modules.text_preprocessing import load_spacy_model, split_lines

EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
PHONE_CANDIDATE_RE = re.compile(r"(?<!\w)\+?\d[\d\s().-]{8,18}\d(?!\w)")
LINKEDIN_RE = re.compile(r"(?:https?://)?(?:www\.)?linkedin\.com/[^\s,;|]+", re.I)
GITHUB_RE = re.compile(r"(?:https?://)?(?:www\.)?github\.com/[^\s,;|]+", re.I)
_TWO_YEARS_RE = re.compile(r"\b(?:19|20)\d{2}\b.*\b(?:19|20)\d{2}\b")

CORE_SECTIONS = ["Education", "Skills", "Projects", "Experience", "Certifications"]

SECTION_ALIASES = {
    "Summary": ["summary", "professional summary", "career objective", "objective", "profile", "about me"],
    "Education": ["education", "academic background", "academics", "educational qualifications", "qualifications"],
    "Skills": ["skills", "technical skills", "key skills", "core competencies", "skills and tools",
               "technical proficiency", "tools and technologies", "technologies"],
    "Projects": ["projects", "academic projects", "personal projects", "key projects", "project work",
                 "selected projects"],
    "Experience": ["experience", "work experience", "professional experience", "internships",
                   "internship", "internship experience", "employment history", "work history",
                   "internships and experience"],
    "Certifications": ["certifications", "certificates", "licenses and certifications",
                       "courses and certifications", "courses", "training and certifications",
                       "certifications and courses"],
    "Achievements": ["achievements", "awards", "awards and achievements", "honors and awards",
                     "accomplishments"],
}
_HEADER_LOOKUP = {alias: name for name, aliases in SECTION_ALIASES.items() for alias in aliases}
_NOT_NAME_WORDS = {"resume", "curriculum", "vitae", "cv"}


def _normalise_header(line: str) -> str:
    line = line.lower().replace("&", " and ")
    line = re.sub(r"[^a-z ]", " ", line)
    return " ".join(line.split())


def _match_header(line: str):
    """Return (section_name, remainder) if the line is a section heading."""
    if ":" in line:
        prefix, rest = line.split(":", 1)
        if len(prefix.split()) <= 4 and _normalise_header(prefix) in _HEADER_LOOKUP:
            return _HEADER_LOOKUP[_normalise_header(prefix)], rest.strip()
    if len(line.split()) <= 5 and _normalise_header(line) in _HEADER_LOOKUP:
        return _HEADER_LOOKUP[_normalise_header(line)], ""
    return None, ""


def detect_sections(text: str) -> dict:
    """Split the resume into {section name: section text} using heading lines.

    A line is a heading if, after lower-casing and removing punctuation, it
    equals a known alias (e.g. "TECHNICAL SKILLS:" -> Skills).
    """
    sections, current = {}, None
    for line in split_lines(text):
        name, rest = _match_header(line)
        if name:
            current = name
            sections.setdefault(current, [])
            if rest:
                sections[current].append(rest)
        elif current:
            sections[current].append(line)
    return {name: "\n".join(lines) for name, lines in sections.items()}


def section_status(sections: dict) -> dict:
    """{core section: True/False}. A section counts only if it has content."""
    return {name: bool(sections.get(name, "").strip()) for name in CORE_SECTIONS}


def _looks_like_name(line: str) -> bool:
    if any(ch.isdigit() for ch in line) or any(ch in line for ch in "@:|/"):
        return False
    if len(line) > 40 or _normalise_header(line) in _HEADER_LOOKUP:
        return False
    words = line.replace(",", " ").split()
    if not 2 <= len(words) <= 4:
        return False
    if any(w.lower().strip(".") in _NOT_NAME_WORDS for w in words):
        return False
    # every word must look like a capitalised name part (Aarav, MEHTA, O'Neil)
    return all(re.fullmatch(r"[A-Za-z][A-Za-z.'-]*", w) and w[0].isupper() for w in words)


def extract_name(text: str):
    """Heuristic: the name is one of the first lines and looks like 2-4 words.

    If that fails and spaCy is installed, fall back to Named Entity
    Recognition and take the first PERSON entity in the top of the resume.
    """
    for line in split_lines(text)[:6]:
        if _looks_like_name(line):
            return line.title() if line.isupper() else line
    nlp = load_spacy_model()
    if nlp is not None:
        for ent in nlp(text[:400]).ents:
            if ent.label_ == "PERSON":
                return ent.text.strip()
    return None


def extract_phone(text: str):
    for match in PHONE_CANDIDATE_RE.finditer(text):
        candidate = match.group().strip()
        digits = re.sub(r"\D", "", candidate)
        if 10 <= len(digits) <= 13 and not _TWO_YEARS_RE.search(candidate):
            return candidate
    return None


def extract_contact_info(text: str) -> dict:
    email = EMAIL_RE.search(text)
    linkedin = LINKEDIN_RE.search(text)
    github = GITHUB_RE.search(text)
    return {
        "name": extract_name(text),
        "email": email.group() if email else None,
        "phone": extract_phone(text),
        "linkedin": linkedin.group() if linkedin else None,
        "github": github.group() if github else None,
    }
