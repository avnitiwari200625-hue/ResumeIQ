# ResumeIQ - Intelligent Resume Analysis Platform

ResumeIQ analyses a PDF resume with Python and NLP. It extracts the text, detects skills and resume sections, compares the skills with a target career field, scores the resume with seven transparent rules and highlights important keywords with TF-IDF. Anonymised results can be exported as CSV files for a Power BI dashboard.

**Live demo:** https://resumeiq-86cxsj5dnbywsuuhg5ubic.streamlit.app/
Click "Continue as guest" and try the sample resumes in the `sample_data` folder.

> The quality score is a rule-based checklist, not an ATS score or a hiring prediction.

> probability. "Not detected" skills only mean the skill was not found in the resume text.

## Features

| Module | What it does | File |
|---|---|---|
| 1. Parsing | Extracts text with PyMuPDF; rejects empty, non-PDF, corrupted, encrypted, oversized and scanned PDFs with clear messages; finds name, e-mail, phone, LinkedIn/GitHub; detects Education, Skills, Projects, Experience, Certifications | `pdf_parser.py`, `resume_structure.py` |
| 2. NLP | Cleaning, tokenisation, stop-word removal; dictionary-based skill extraction in 6 categories | `text_preprocessing.py`, `skill_extraction.py` |
| 3. Career analysis | Coverage for Data Science, Machine Learning, Web Development, Python Development | `career_analysis.py` |
| 4. Quality | 7-criterion, 100-point rule-based score with explanations and suggestions | `resume_evaluation.py` |
| 5. Insights | TF-IDF keywords, frequency, repeated words, spaCy NER (optional) | `keyword_analysis.py` |
| 6. Reports | CSV and PDF download | `report_generator.py` |
| 7. Power BI | Six anonymised CSV files, live dashboard preview, report embedding, starter-pack download | `export_csv.py`, `powerbi.py`, `powerbi/` |
| 8. Interface | Sign-in page (Google or guest), custom design system, six pages | `app.py`, `ui.py`, `auth.py` |

## Technologies

Python, Streamlit, PyMuPDF, spaCy (optional, NER only), Pandas, NumPy, Scikit-learn (TF-IDF), ReportLab (PDF report), Authlib (Google sign-in), Power BI, Docker, Git.
Tokenisation and stop-words are implemented in the project itself, so **NLTK is not needed** and no data downloads are required.

## Project structure

```
ResumeIQ/
├── app.py                  # Streamlit interface (6 pages)
├── requirements.txt  Dockerfile  docker-compose.yml
├── modules/                # all analysis logic, one responsibility per file
├── data/                   # skill_dictionary.json, career_skills.json
│   (modules/ui.py = design system, modules/auth.py = sign-in helpers, modules/powerbi.py = Power BI helpers)
├── tests/                  # unit tests (unittest)
├── sample_data/            # 3 fictional resumes (.txt + .pdf) and one image-only PDF
├── scripts/                # make_sample_pdfs.py, build_sample_exports.py
├── exports/                # your Power BI CSV files (git-ignored)
├── powerbi/                # POWERBI_SETUP.md + fictional sample datasets
└── docs/                   # VIVA_GUIDE.md, GOOGLE_LOGIN_SETUP.md, screenshots/
```

## Run locally

```bash
python -m venv venv
venv\Scripts\activate            # Windows   (macOS/Linux: source venv/bin/activate)
pip install -r requirements.txt
python -m spacy download en_core_web_sm     # optional, enables Named Entity Recognition
streamlit run app.py
```
Open http://localhost:8501 and try `sample_data/sample_a_data_science.pdf`.

## Run with Docker

```bash
docker compose up --build        # start  (first build takes a few minutes)
docker compose down              # stop
```
The app is at http://localhost:8501 and Power BI CSV files appear in `./exports`.

## Tests

```bash
python -m unittest discover -v
```
70 tests cover preprocessing, skill extraction, career analysis, structure detection, scoring, keywords,
reports, exports, privacy, HTML escaping, Power BI helpers and sign-in helpers. 3 tests that read real PDFs run only when PyMuPDF is installed.

## How the quality score works (100 points)

| Criterion | Max | Rule |
|---|---|---|
| Contact information | 10 | e-mail 5, phone 3, LinkedIn/GitHub 2 |
| Section completeness | 25 | Education 6, Skills 6, Projects 6, Experience/Internships 5, Certifications 2 |
| Project & experience descriptions | 15 | 8+ bullet points = full marks, proportional below |
| Action verbs | 15 | 60%+ of bullets start with an action verb = full marks |
| Measurable achievements | 15 | 3+ bullets containing numbers (%, counts, amounts) = full marks |
| Repetitive wording | 10 | -2 for each extra bullet beyond 2 that starts with the same word |
| Length & readability | 10 | 250-800 words (6 points); bullets of 8-25 words on average (4 points) |

Skill coverage = (2 x core skills found + good-to-have skills found) / (2 x core total + good-to-have total).

## Google sign-in

Optional. Without setup, the sign-in page offers **Continue as guest**. To enable Google sign-in follow
[`docs/GOOGLE_LOGIN_SETUP.md`](docs/GOOGLE_LOGIN_SETUP.md). Google details are shown in the sidebar only and are never
stored or exported.

## Power BI

The **Power BI Analytics** page has three tabs:
1. **Dashboard preview** - the same six datasets Power BI reads, drawn inside the app (works immediately, also with fictional sample data).
2. **Power BI report** - embeds your published report (paste its `app.powerbi.com` link, or set `POWERBI_REPORT_URL`).
3. **Data & setup** - download a starter pack (CSV files + setup guide) to open in Power BI Desktop.

See [`powerbi/POWERBI_SETUP.md`](powerbi/POWERBI_SETUP.md) for the table descriptions, relationships, DAX measures and
the visual-by-visual layout. A `.pbix` file is not included because it must be built in Power BI Desktop (Windows).

## Privacy

* Uploaded PDFs are processed in memory and never written to disk.
* Power BI exports contain no name, contact details or file name (random analysis id only).
* Keywords may still contain employer or college names; review `exports/keywords.csv` before sharing.

## Screenshots

Add your own screenshots to `docs/screenshots/` after running the app and reference them here, for example
`![Analysis page](docs/screenshots/analysis.png)`. (No screenshots are included yet.)

## Known limitations

* Only **text-based** PDFs work; scanned PDFs are rejected (no OCR).
* Skills come from a fixed dictionary; unlisted skills are not found. Short names such as "C" and "R" are only
  detected as "C programming" / "R language" to avoid false matches.
* Section detection needs headings on their own line (or `Heading: text`). Creative multi-column layouts can confuse it.
* Name and phone detection are heuristics and can miss or mis-read unusual formats.
* Soft skills are found only when the exact words appear.
* spaCy NER is a general model and is often inaccurate on resumes.
* Career-field skill lists are one reasonable choice, not an industry standard.

## Future scope (not in Version 1)

Job-description matching, advanced ML-based resume classification, AI-generated resume suggestions,
more career fields, online deployment.
