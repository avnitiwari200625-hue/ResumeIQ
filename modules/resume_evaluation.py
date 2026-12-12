"""Module 4 - transparent, rule-based resume quality score (0-100).

Seven criteria, each with a fixed maximum. The score is simply their sum, so
every point can be traced back to a rule. It is NOT an ATS score and NOT a
hiring probability.
"""
import re
from collections import Counter

from modules.resume_structure import CORE_SECTIONS
from modules.text_preprocessing import split_lines

DISCLAIMER = (
    "This score comes from simple, visible rules (see the breakdown). It is not an official "
    "ATS score and says nothing about your chances of being hired."
)

SECTION_POINTS = {"Education": 6, "Skills": 6, "Projects": 6, "Experience": 5, "Certifications": 2}
MAX_POINTS = {
    "Contact information": 10,
    "Section completeness": 25,
    "Project & experience descriptions": 15,
    "Action verbs": 15,
    "Measurable achievements": 15,
    "Repetitive wording": 10,
    "Length & readability": 10,
}
FULL_MARKS_DESCRIPTION_LINES = 8     # 8+ bullet points = full marks
FULL_MARKS_VERB_RATIO = 0.60         # 60% of bullets start with an action verb
FULL_MARKS_MEASURABLE_LINES = 3      # 3+ bullets with numbers = full marks
MIN_LINES_TO_JUDGE = 3
IDEAL_WORDS = (250, 800)

ACTION_VERBS = set("""
achieved analysed analyzed applied architected automated built classified cleaned collaborated
completed configured conducted constructed containerized containerised coordinated created debugged
delivered deployed designed developed documented enhanced engineered established evaluated executed
extracted forecasted formulated generated identified implemented improved increased initiated
integrated launched led leveraged managed mentored migrated modeled modelled monitored optimised
optimized organised organized performed predicted prepared presented programmed published ranked
reduced refactored researched resolved scraped secured simplified solved spearheaded streamlined
supported tested trained validated visualised visualized won wrote
""".split())

WEAK_PHRASES = [
    "responsible for", "worked on", "helped with", "helped in", "involved in", "duties included",
    "assisted in", "participated in", "tasked with", "was part of",
    "hardworking", "hard working", "team player", "quick learner", "fast learner",
]

MEASURABLE_RE = re.compile(
    r"(\d+(?:\.\d+)?\s?%)"                                   # 78%
    r"|([$\u20b9\u20ac\u00a3]\s?\d)"                          # $5, rupee/euro/pound amounts
    r"|(\b\d+(?:\.\d+)?x\b)"                                  # 3x
    r"|(\b\d[\d,]*\+?[kKmM]\b)"                               # 50k, 2M
    r"|(\b\d[\d,]*\+?\s+(?:users|customers|clients|students|records|rows|samples|images|requests|"
    r"participants|members|teams|models|datasets|features|downloads|visitors|endpoints|pages|events|"
    r"transactions|tickets|people|employees|products|hours|regions|columns|engineers)\b)",
    re.I,
)


def _result(criterion, points, explanation, **details):
    return {
        "criterion": criterion,
        "points": round(points, 1),
        "max_points": MAX_POINTS[criterion],
        "explanation": explanation,
        "details": details,
    }


def description_lines(sections: dict) -> list:
    """Bullet points from the Projects and Experience sections.

    If a section has "- " bullets we use those; otherwise we fall back to
    lines of 8+ words (so plain paragraphs still count).
    """
    lines = []
    for name in ("Projects", "Experience"):
        section_lines = split_lines(sections.get(name, ""))
        bullets = [ln[2:].strip() for ln in section_lines if ln.startswith("- ")]
        if bullets:
            lines.extend(bullets)
        else:
            lines.extend(ln for ln in section_lines if len(ln.split()) >= 8)
    return lines


def _first_word(line: str) -> str:
    match = re.match(r"[A-Za-z]+", line)
    return match.group().lower() if match else ""


def _score_contact(contact):
    missing = []
    points = 0
    if contact.get("email"): points += 5
    else: missing.append("email")
    if contact.get("phone"): points += 3
    else: missing.append("phone number")
    if contact.get("linkedin") or contact.get("github"): points += 2
    else: missing.append("LinkedIn or GitHub link")
    return _result("Contact information", points,
                   "Email = 5, phone = 3, LinkedIn or GitHub link = 2.", missing=missing)


def _score_sections(status):
    points = sum(SECTION_POINTS[s] for s in CORE_SECTIONS if status.get(s))
    missing = [s for s in CORE_SECTIONS if not status.get(s)]
    return _result("Section completeness", points,
                   "Education 6, Skills 6, Projects 6, Experience/Internships 5, Certifications 2 "
                   "(a section counts only if it has content).", missing=missing)


def _score_descriptions(lines):
    n = len(lines)
    points = 15 * min(1, n / FULL_MARKS_DESCRIPTION_LINES)
    return _result("Project & experience descriptions", points,
                   f"{FULL_MARKS_DESCRIPTION_LINES}+ bullet points under Projects/Experience = full marks "
                   "(proportional below that).", bullet_count=n)


def _score_action_verbs(lines):
    if len(lines) < MIN_LINES_TO_JUDGE:
        return _result("Action verbs", 0,
                       f"Needs at least {MIN_LINES_TO_JUDGE} bullet points to be judged, so 0 points.",
                       ratio=0.0, bullets_with_verb=0, bullets_without_verb=[])
    with_verb = [ln for ln in lines if _first_word(ln) in ACTION_VERBS]
    without = [ln for ln in lines if _first_word(ln) not in ACTION_VERBS]
    ratio = len(with_verb) / len(lines)
    points = 15 * min(1, ratio / FULL_MARKS_VERB_RATIO)
    return _result("Action verbs", points,
                   f"Share of bullet points that start with an action verb; {int(FULL_MARKS_VERB_RATIO * 100)}% "
                   "or more = full marks.",
                   ratio=round(ratio, 2), bullets_with_verb=len(with_verb), bullets_without_verb=without)


def count_measurable_lines(lines) -> int:
    return sum(1 for ln in lines if MEASURABLE_RE.search(ln))


def _score_achievements(lines):
    n = count_measurable_lines(lines)
    points = 15 * min(1, n / FULL_MARKS_MEASURABLE_LINES)
    return _result("Measurable achievements", points,
                   f"Bullet points containing numbers such as %, counts or amounts; "
                   f"{FULL_MARKS_MEASURABLE_LINES}+ = full marks.", measurable_lines=n)


def _score_repetition(lines):
    if len(lines) < MIN_LINES_TO_JUDGE:
        return _result("Repetitive wording", 0,
                       f"Needs at least {MIN_LINES_TO_JUDGE} bullet points to be judged, so 0 points.",
                       repeated_starts={})
    starts = Counter(_first_word(ln) for ln in lines if _first_word(ln))
    repeated = {w: c for w, c in starts.items() if c > 2}
    penalty = sum(2 * (c - 2) for c in repeated.values())
    return _result("Repetitive wording", max(0, 10 - penalty),
                   "Starts at 10. Every time the same first word begins more than 2 bullet points, "
                   "2 points are lost per extra bullet.", repeated_starts=repeated)


def _score_length(text, lines):
    words = len(text.split())
    low, high = IDEAL_WORDS
    if low <= words <= high:
        length_pts = 6.0
    elif 100 <= words < low:
        length_pts = 6 * (words - 100) / (low - 100)
    elif high < words <= 1200:
        length_pts = 6 * (1200 - words) / (1200 - high)
    else:
        length_pts = 0.0
    if lines:
        avg = sum(len(ln.split()) for ln in lines) / len(lines)
        if 8 <= avg <= 25: read_pts = 4.0
        elif avg < 8: read_pts = 4 * avg / 8
        else: read_pts = max(0.0, 4 * (40 - avg) / 15)
    else:
        avg, read_pts = 0.0, 0.0
    return _result("Length & readability", length_pts + read_pts,
                   f"Length (6 points): {low}-{high} words is ideal. Readability (4 points): bullet points "
                   "of 8-25 words on average are ideal.",
                   word_count=words, avg_words_per_bullet=round(avg, 1))


def find_weak_phrases(text: str) -> list:
    hits, seen = [], set()
    for line in split_lines(text):
        lowered = line.lower()
        for phrase in WEAK_PHRASES:
            if phrase in lowered and (phrase, line) not in seen:
                seen.add((phrase, line))
                hits.append({"phrase": phrase, "line": line[:110]})
    return hits


def rating_for(score: float) -> str:
    if score >= 85: return "Strong"
    if score >= 70: return "Good"
    if score >= 50: return "Fair"
    return "Needs work"


def _suggestions(results, weak_phrases):
    by_name = {r["criterion"]: r for r in results}
    tips = []
    c = by_name["Contact information"]
    if c["details"]["missing"]:
        tips.append("Add missing contact details: " + ", ".join(c["details"]["missing"]) + ".")
    s = by_name["Section completeness"]
    if s["details"]["missing"]:
        tips.append("Add or clearly label these sections: " + ", ".join(s["details"]["missing"]) +
                    ". Use standard headings such as 'Projects' or 'Internships'.")
    d = by_name["Project & experience descriptions"]
    if d["points"] < 0.7 * d["max_points"]:
        tips.append(f"Describe your projects and experience with more bullet points "
                    f"(found {d['details']['bullet_count']}, aim for {FULL_MARKS_DESCRIPTION_LINES}+).")
    a = by_name["Action verbs"]
    if a["points"] < 0.7 * a["max_points"]:
        tips.append("Start bullet points with action verbs such as built, designed, automated or analysed "
                    f"({int(a['details']['ratio'] * 100)}% of yours currently do).")
    m = by_name["Measurable achievements"]
    if m["points"] < 0.7 * m["max_points"]:
        tips.append("Add real numbers where you have them, e.g. accuracy, dataset size, time saved or users "
                    f"reached (bullet points with numbers found: {m['details']['measurable_lines']}).")
    r = by_name["Repetitive wording"]
    if r["details"].get("repeated_starts"):
        words = ", ".join(f"'{w}' ({c}x)" for w, c in r["details"]["repeated_starts"].items())
        tips.append(f"Vary how your bullet points begin; these openers repeat: {words}.")
    l = by_name["Length & readability"]
    if l["points"] < 0.7 * l["max_points"]:
        tips.append(f"Your resume has {l['details']['word_count']} words; aim for about "
                    f"{IDEAL_WORDS[0]}-{IDEAL_WORDS[1]} with bullet points of 8-25 words.")
    if weak_phrases:
        tips.append("Replace vague phrases (e.g. '" + weak_phrases[0]["phrase"] +
                    "') with a specific action and result.")
    return tips or ["No major issues found by these rules. Keep your content specific and up to date."]


def evaluate_resume(text: str, sections: dict, contact: dict, status: dict) -> dict:
    lines = description_lines(sections)
    extra = split_lines(sections.get("Summary", "")) + split_lines(sections.get("Achievements", ""))
    results = [
        _score_contact(contact),
        _score_sections(status),
        _score_descriptions(lines),
        _score_action_verbs(lines),
        _score_achievements(lines + extra),
        _score_repetition(lines),
        _score_length(text, lines),
    ]
    score = round(sum(r["points"] for r in results), 1)
    weak = find_weak_phrases(text)
    return {
        "score": score,
        "rating": rating_for(score),
        "criteria": results,
        "weak_phrases": weak,
        "suggestions": _suggestions(results, weak),
        "disclaimer": DISCLAIMER,
    }
