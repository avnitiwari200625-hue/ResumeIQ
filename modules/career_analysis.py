"""Module 3 - compare detected skills with a target career field."""
import json
from functools import lru_cache
from pathlib import Path

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "career_skills.json"
CORE_WEIGHT = 2   # a core skill counts double in the overall coverage
OPTIONAL_WEIGHT = 1

NOTE = (
    "'Not detected' only means the skill was not found in the uploaded resume text. "
    "It does not prove that you lack the skill - you may simply have not written it down."
)


@lru_cache(maxsize=1)
def load_career_skills() -> dict:
    with open(DATA_FILE, encoding="utf-8") as f:
        return json.load(f)


def list_career_fields() -> list:
    return list(load_career_skills())


def _pct(part: int, total: int) -> float:
    return round(100 * part / total, 1) if total else 0.0


def analyze_career_field(detected_skills, field: str) -> dict:
    """Compute coverage of the field's required skills.

    core coverage     = detected core skills / all core skills
    optional coverage = detected good-to-have skills / all good-to-have skills
    overall coverage  = (2 * core found + optional found) / (2 * core total + optional total)
    """
    fields = load_career_skills()
    if field not in fields:
        raise ValueError(f"Unknown career field: {field!r}")
    detected = set(detected_skills)
    core, optional = fields[field]["core"], fields[field]["good_to_have"]

    core_found = [s for s in core if s in detected]
    core_missing = [s for s in core if s not in detected]
    opt_found = [s for s in optional if s in detected]
    opt_missing = [s for s in optional if s not in detected]

    weighted_found = CORE_WEIGHT * len(core_found) + OPTIONAL_WEIGHT * len(opt_found)
    weighted_total = CORE_WEIGHT * len(core) + OPTIONAL_WEIGHT * len(optional)
    return {
        "field": field,
        "core_found": core_found,
        "core_missing": core_missing,
        "optional_found": opt_found,
        "optional_missing": opt_missing,
        "core_coverage_pct": _pct(len(core_found), len(core)),
        "optional_coverage_pct": _pct(len(opt_found), len(optional)),
        "coverage_pct": _pct(weighted_found, weighted_total),
        "note": NOTE,
    }
