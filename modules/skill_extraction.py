"""Module 2b - dictionary-based skill extraction and categorisation."""
import json
import re
from functools import lru_cache
from pathlib import Path

import pandas as pd

DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "skill_dictionary.json"


@lru_cache(maxsize=1)
def load_skill_dictionary() -> dict:
    with open(DATA_FILE, encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def _compiled_patterns() -> list:
    """Build ONE regular expression per skill.

    * all aliases of a skill are joined with "|", longest first, so
      "react.js" is matched as a whole and counted once (not also as "react");
    * the look-around guards stop partial-word matches ("java" must not match
      inside "javascript", and "sql" must not match inside "mysql").
    """
    patterns = []
    for category, skills in load_skill_dictionary().items():
        for skill, aliases in skills.items():
            names = sorted({skill.lower(), *[a.lower() for a in aliases]}, key=len, reverse=True)
            body = "|".join(re.escape(n) for n in names)
            regex = re.compile(rf"(?<![a-z0-9+#])(?:{body})(?![a-z0-9+#])")
            patterns.append((skill, category, regex))
    return patterns


def extract_skills(text: str) -> list:
    """Return [{"skill", "category", "mentions"}] for every skill found."""
    lowered = text.lower()
    found = []
    for skill, category, regex in _compiled_patterns():
        mentions = len(regex.findall(lowered))
        if mentions:
            found.append({"skill": skill, "category": category, "mentions": mentions})
    order = {c: i for i, c in enumerate(load_skill_dictionary())}
    return sorted(found, key=lambda s: (order[s["category"]], -s["mentions"], s["skill"]))


def category_counts(skills: list) -> dict:
    """Number of distinct skills per category (every category is listed)."""
    counts = {c: 0 for c in load_skill_dictionary()}
    for s in skills:
        counts[s["category"]] += 1
    return counts


def skills_to_dataframe(skills: list) -> pd.DataFrame:
    return pd.DataFrame(skills, columns=["skill", "category", "mentions"])


def all_skill_tokens() -> set:
    """Every word that is part of a skill alias (used to ignore skills when
    looking for over-used words)."""
    tokens = set()
    for skills in load_skill_dictionary().values():
        for skill, aliases in skills.items():
            for name in [skill, *aliases]:
                tokens.update(re.findall(r"[a-z0-9+#.]+", name.lower()))
    return tokens
