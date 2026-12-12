"""Build FICTIONAL sample Power BI datasets in powerbi/sample_data/.

Run from the project root:  python scripts/build_sample_exports.py
"""
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from modules.export_csv import export_for_powerbi
from modules.pipeline import analyze_resume_text

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "powerbi" / "sample_data"
RUNS = [  # (text file, label, career field)
    ("sample_a_data_science", "Sample A", "Data Science"),
    ("sample_a_data_science", "Sample A", "Machine Learning"),
    ("sample_b_web_developer", "Sample B", "Web Development"),
    ("sample_b_web_developer", "Sample B", "Python Development"),
    ("sample_c_weak_resume", "Sample C", "Python Development"),
    ("sample_c_weak_resume", "Sample C", "Data Science"),
]

if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    for stem, label, field in RUNS:
        text = (ROOT / "sample_data" / "resumes_txt" / f"{stem}.txt").read_text(encoding="utf-8")
        export_for_powerbi(analyze_resume_text(text, field), OUT, label=label)
        print("exported", label, "-", field)
