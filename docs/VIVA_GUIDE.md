# Viva guide - ResumeIQ

## 30-second summary
"ResumeIQ takes a text-based PDF resume, extracts the text with PyMuPDF, finds skills using a predefined
dictionary, compares them with a chosen career field, scores the resume with seven transparent rules,
finds keywords with TF-IDF, and exports anonymised CSV files for a Power BI dashboard."

## Pipeline (`modules/pipeline.py`)
`PDF bytes -> extract text -> clean text -> contact + sections -> skills -> career coverage -> quality score -> keywords -> results dict -> reports / CSV exports`

## Key techniques and how to explain them
| Question | Short answer | Code |
|---|---|---|
| Why a regular expression with look-around for skills? | `(?<![a-z0-9+#])skill(?![a-z0-9+#])` stops partial matches, so "java" is not found in "javascript" and "sql" not in "mysql". | `skill_extraction._compiled_patterns` |
| Why one regex per skill with aliases joined by `|`? | "React.js" and "React" are the same skill; longest alias first so a mention is counted once. | same |
| What is tokenisation? | Splitting text into words. Ours keeps `c++`, `c#`, `node.js` intact. | `text_preprocessing.tokenize` |
| What are stop words? | Very common words (the, and) that carry no meaning for keywords. | `STOP_WORDS` |
| What is TF-IDF? | Term frequency x inverse document frequency: a word scores high if it is frequent in a line but rare across lines. We treat each resume line as a document and sum a term's scores. | `keyword_analysis.tfidf_keywords` |
| Why not cosine similarity? | Version 1 has no job description to compare against; that is listed as future scope. | README |
| How is coverage computed? | Weighted share of required skills found; core skills count double. | `career_analysis.analyze_career_field` |
| Why is the score rule-based, not ML? | It must be explainable: every point maps to a visible rule. There is no labelled data to train a model fairly. | `resume_evaluation.py` |
| What is NER? | A pre-trained spaCy model labels organisations, places and dates. It is optional and can be wrong on resumes. | `keyword_analysis.extract_entities` |
| How do you handle bad files? | Typed exceptions (`InvalidPDFError`, `ScannedPDFError`, `EncryptedPDFError`) with friendly messages; no OCR. | `pdf_parser.py` |
| How does Google sign-in work? | Streamlit's `st.login()` uses OpenID Connect: the user signs in on Google's page and Streamlit receives an ID token with name/e-mail. We never see the password and store nothing. | `app.py`, `modules/auth.py` |
| Why escape HTML in the interface? | Resume text is untrusted. Text placed in custom HTML could contain tags or scripts, so every value goes through `ui.esc()`; a test checks it. | `modules/ui.py`, `tests/test_ui.py` |
| How is Power BI integrated? | Python exports six anonymised CSVs; Power BI models them (relationships + DAX); the app previews the same aggregates, can embed the published report, and offers a starter-pack download. | `export_csv.py`, `powerbi.py` |
| How is privacy handled? | PDFs stay in memory; CSV exports hold only a random id and no personal fields; a test checks nothing leaks. | `export_csv.py`, `tests/` |

## Honest limitations (examiners like these)
Dictionary-only skills, no OCR, heuristic name/phone/section detection, scoring weights are my design choices,
general NER model.

## Likely follow-ups
* "How would you improve it?" -> job-description matching with cosine similarity, a larger skill dictionary, OCR.
* "How did you test it?" -> `python -m unittest discover -v` plus three sample resumes of different quality.
* "Is the score accurate?" -> It is a checklist of resume-writing best practices, not a prediction.
