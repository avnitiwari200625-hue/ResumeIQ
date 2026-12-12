"""Power BI helpers: URL validation, a live preview of the dashboard data, and a starter pack."""
import io
import zipfile
from pathlib import Path
from urllib.parse import urlparse

import pandas as pd

from modules.export_csv import FILES

POWERBI_HOSTS = ("app.powerbi.com", "app.powerbigov.us", "app.powerbi.cn")
TABLE_NAMES = list(FILES)


def is_valid_powerbi_url(url) -> bool:
    """Only https links on official Power BI hosts may be embedded or opened."""
    if not isinstance(url, str):
        return False
    parsed = urlparse(url.strip())
    return parsed.scheme == "https" and (parsed.hostname or "") in POWERBI_HOSTS


def load_tables(export_dir) -> dict:
    """{table name: DataFrame} for every CSV that exists (empty dict if none)."""
    tables = {}
    for key, filename in FILES.items():
        path = Path(export_dir) / filename
        if path.exists():
            tables[key] = pd.read_csv(path)
    return tables


def build_dashboard_data(tables: dict):
    """Aggregate the CSV tables into the numbers behind each Power BI visual.

    Returns None when there is nothing to show. This mirrors the measures in
    powerbi/POWERBI_SETUP.md, so the in-app preview and the Power BI report agree.
    """
    analyses = tables.get("analyses")
    if analyses is None or analyses.empty:
        return None
    skills = tables.get("skills", pd.DataFrame(columns=["category", "skill"]))
    sections = tables.get("sections", pd.DataFrame(columns=["section", "present"]))
    keywords = tables.get("keywords", pd.DataFrame(columns=["keyword", "frequency"]))
    quality = tables.get("quality", pd.DataFrame(columns=["criterion", "pct_of_max"]))
    coverage = tables.get("coverage", pd.DataFrame(columns=["requirement_level", "is_detected"]))

    def pairs(series, ndigits=1):
        """[(label, value)] with whole numbers when ndigits is 0."""
        return [(str(k), round(float(v), ndigits) if ndigits else int(round(float(v)))) for k, v in series.items()]

    detected_vs_missing = {}
    for level in ("Core", "Good to have"):
        part = coverage[coverage["requirement_level"] == level]
        detected_vs_missing[level] = (int(part["is_detected"].sum()), int((1 - part["is_detected"]).sum()))

    return {
        "n_analyses": len(analyses),
        "avg_quality": round(float(analyses["quality_score"].mean()), 1),
        "avg_coverage": round(float(analyses["skill_coverage_pct"].mean()), 1),
        "total_skills": int(analyses["skills_detected"].sum()),
        "categories": skills.groupby("category")["skill"].count().sort_values(ascending=False).to_dict(),
        "field_coverage": pairs(analyses.groupby("career_field")["skill_coverage_pct"].mean()
                                .sort_values(ascending=False)),
        "sections": pairs(100 * sections.groupby("section")["present"].mean(), 0),
        "keywords": pairs(keywords.groupby("keyword")["frequency"].sum().sort_values(ascending=False).head(10), 0),
        "criteria": pairs(quality.groupby("criterion")["pct_of_max"].mean(), 0),
        "comparison": [(f"{r.resume_label} - {r.career_field}", float(r.quality_score), float(r.skill_coverage_pct))
                       for r in analyses.itertuples()],
        "detected_vs_missing": detected_vs_missing,
    }


def build_powerbi_pack(source_dir, setup_doc=None) -> bytes:
    """A zip with the CSV files (data/) and the setup guide, ready to open in Power BI."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for filename in FILES.values():
            path = Path(source_dir) / filename
            if path.exists():
                zf.write(path, f"data/{filename}")
        if setup_doc and Path(setup_doc).exists():
            zf.write(setup_doc, "POWERBI_SETUP.md")
        zf.writestr("README.txt",
                    "ResumeIQ Power BI starter pack\n"
                    "1. Extract this zip.\n"
                    "2. Power BI Desktop > Get data > Folder (or Text/CSV) > choose the data folder.\n"
                    "3. Follow POWERBI_SETUP.md for relationships, DAX measures and visuals.\n"
                    "The CSV files contain no names, contact details or file names.\n")
    return buffer.getvalue()
