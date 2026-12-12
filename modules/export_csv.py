"""Module 7 - export anonymised, Power BI-ready CSV files.

Privacy rules applied here:
* no name, email, phone, links or file name are ever written;
* each analysis gets a random 8-character id;
* the person's own name is already removed from the keyword list.
"""
import uuid
from pathlib import Path

import pandas as pd

FILES = {
    "analyses": "analyses.csv",
    "skills": "skills_detected.csv",
    "coverage": "career_coverage.csv",
    "sections": "section_completeness.csv",
    "keywords": "keywords.csv",
    "quality": "quality_breakdown.csv",
}


def _append(df: pd.DataFrame, path: Path) -> None:
    df.to_csv(path, mode="a", header=not path.exists(), index=False, encoding="utf-8")


def _next_label(path: Path) -> str:
    return f"Resume {len(pd.read_csv(path)) + 1}" if path.exists() else "Resume 1"


def export_for_powerbi(analysis: dict, export_dir="exports", label=None) -> str:
    """Append one analysis to the six CSV files and return its analysis_id."""
    out = Path(export_dir)
    out.mkdir(parents=True, exist_ok=True)
    aid = uuid.uuid4().hex[:8]
    career, quality = analysis["career"], analysis["quality"]
    label = label or _next_label(out / FILES["analyses"])

    _append(pd.DataFrame([{
        "analysis_id": aid,
        "resume_label": label,
        "analyzed_at": analysis["analyzed_at"],
        "career_field": analysis["career_field"],
        "quality_score": quality["score"],
        "quality_rating": quality["rating"],
        "skill_coverage_pct": career["coverage_pct"],
        "core_coverage_pct": career["core_coverage_pct"],
        "optional_coverage_pct": career["optional_coverage_pct"],
        "skills_detected": len(analysis["skills"]),
        "word_count": analysis["word_count"],
        "sections_found": sum(analysis["section_status"].values()),
        "sections_expected": len(analysis["section_status"]),
    }]), out / FILES["analyses"])

    _append(pd.DataFrame(
        [{"analysis_id": aid, "skill": s["skill"], "category": s["category"], "mentions": s["mentions"]}
         for s in analysis["skills"]],
        columns=["analysis_id", "skill", "category", "mentions"]), out / FILES["skills"])

    coverage_rows = []
    for level, found, missing in (("Core", career["core_found"], career["core_missing"]),
                                  ("Good to have", career["optional_found"], career["optional_missing"])):
        coverage_rows += [(aid, career["field"], s, level, "Detected", 1) for s in found]
        coverage_rows += [(aid, career["field"], s, level, "Not detected", 0) for s in missing]
    _append(pd.DataFrame(coverage_rows, columns=["analysis_id", "career_field", "skill", "requirement_level",
                                                 "status", "is_detected"]), out / FILES["coverage"])

    _append(pd.DataFrame(
        [(aid, name, int(present)) for name, present in analysis["section_status"].items()],
        columns=["analysis_id", "section", "present"]), out / FILES["sections"])

    kw = analysis["tfidf"][["keyword", "tfidf_score", "frequency"]].copy()
    kw.insert(0, "analysis_id", aid)
    _append(kw, out / FILES["keywords"])

    _append(pd.DataFrame(
        [(aid, c["criterion"], c["points"], c["max_points"], round(100 * c["points"] / c["max_points"], 1))
         for c in quality["criteria"]],
        columns=["analysis_id", "criterion", "points", "max_points", "pct_of_max"]), out / FILES["quality"])
    return aid


def load_analyses(export_dir="exports") -> pd.DataFrame:
    path = Path(export_dir) / FILES["analyses"]
    return pd.read_csv(path) if path.exists() else pd.DataFrame()
