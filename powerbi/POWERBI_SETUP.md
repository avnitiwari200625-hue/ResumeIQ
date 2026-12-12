# Power BI setup for ResumeIQ

ResumeIQ writes six small, **anonymised** CSV files. Power BI reads them and you build the dashboard on top.
(A ready-made `.pbix` file is not included: Power BI Desktop only runs on Windows, so the dashboard has to be
built on your machine. The steps below take about 30 minutes.)

## 1. Where the data comes from

| Folder | Content |
|---|---|
| `powerbi/sample_data/` | **Fictional** sample data (6 analyses of 3 sample resumes). Use it to build the dashboard first. |
| `exports/` | Your real data. Filled automatically each time you analyse a resume with the "Add anonymised results to the Power BI datasets" box ticked. |

Regenerate the sample data any time with `python scripts/build_sample_exports.py`.

## 2. The six tables

| File | One row per | Key columns |
|---|---|---|
| `analyses.csv` | analysis | analysis_id, resume_label, career_field, quality_score, quality_rating, skill_coverage_pct, core_coverage_pct, skills_detected, word_count, sections_found |
| `skills_detected.csv` | detected skill | analysis_id, skill, category, mentions |
| `career_coverage.csv` | required skill of the chosen field | analysis_id, career_field, skill, requirement_level (Core / Good to have), status (Detected / Not detected), is_detected (1/0) |
| `section_completeness.csv` | section | analysis_id, section, present (1/0) |
| `keywords.csv` | top TF-IDF keyword | analysis_id, keyword, tfidf_score, frequency |
| `quality_breakdown.csv` | score criterion | analysis_id, criterion, points, max_points, pct_of_max |

## 3. Load the data

1. Open **Power BI Desktop** > **Get data** > **Text/CSV**.
2. Select `analyses.csv` > **Load**. Repeat for the other five files (or use **Get data > Folder** and combine).
3. If a number column loads as text, fix it in **Transform data** (for example `quality_score` = Decimal number).

To switch from sample data to your real data later: **Transform data > Data source settings > Change source**
and point each file to the `exports/` folder, then press **Refresh**.

## 4. Relationships (Model view)

`analyses` is the "one" side. Create one-to-many relationships (single direction) from
`analyses[analysis_id]` to `[analysis_id]` in each of the other five tables.

## 5. DAX measures (Modeling > New measure)

```DAX
Average Quality Score = AVERAGE(analyses[quality_score])

Average Skill Coverage % = AVERAGE(analyses[skill_coverage_pct])

Skills Detected Total = SUM(analyses[skills_detected])

Core Skills Detected % =
DIVIDE(
    CALCULATE(COUNTROWS(career_coverage), career_coverage[requirement_level] = "Core", career_coverage[is_detected] = 1),
    CALCULATE(COUNTROWS(career_coverage), career_coverage[requirement_level] = "Core")
) * 100

Section Completeness % = DIVIDE(SUM(section_completeness[present]), COUNTROWS(section_completeness)) * 100
```

## 6. Suggested report page (all five required views)

| Visual | Type | Fields |
|---|---|---|
| KPI cards | Card | Average Quality Score, Average Skill Coverage %, Skills Detected Total |
| Skill distribution by category | Donut or bar | Axis: `skills_detected[category]`; Values: Count of `skills_detected[skill]` |
| Career-field skill coverage | Clustered bar | Axis: `analyses[career_field]`; Values: Average Skill Coverage % (optional second value: Core Skills Detected %) |
| Section completeness | Bar | Axis: `section_completeness[section]`; Values: Section Completeness % |
| Keyword frequency | Bar (Top 10) | Axis: `keywords[keyword]`; Values: Sum of `keywords[frequency]` |
| Resume quality indicators | Clustered bar | Axis: `quality_breakdown[criterion]`; Values: Average of `quality_breakdown[pct_of_max]` |
| Comparison of resumes | Clustered column | Axis: `analyses[resume_label]`; Values: `quality_score`, `skill_coverage_pct` |
| Matching vs undetected skills | Stacked bar | Axis: `career_coverage[requirement_level]`; Legend: `career_coverage[status]`; Values: Count of `skill` |

Add **slicers** for `analyses[career_field]` and `analyses[resume_label]` so every visual can be filtered.
Use a light theme, navy text and one teal accent to match the web app.

## 7. Show the report inside the web app

1. In Power BI Desktop: **Home > Publish** to your Power BI workspace (sign in with a Microsoft account).
2. In the Power BI service open the report > **File > Embed report > Publish to web (public)** and copy the link.
   Use this **only for the fictional sample data**: anyone with the link can open it.
   (Some personal accounts cannot use Publish to web; then use **Open in Power BI** and sign in instead.)
3. In ResumeIQ open **Power BI Analytics > Power BI report** and paste the link, or set it once in PowerShell:
   `$env:POWERBI_REPORT_URL="https://app.powerbi.com/view?r=..."` before `streamlit run app.py`.
Only `https://app.powerbi.com/...` links are accepted.

## 8. Privacy

* The CSV files contain **no** name, e-mail, phone number, links or file name; each analysis has a random id.
* Keywords come from the resume text, so they may still include a college or employer name.
  Check `keywords.csv` before sharing a dashboard with anyone else.
* Do **not** use "Publish to web". If you publish, restrict the report to people in your own workspace.
* Showing the dashboard in the web app: set the `POWERBI_REPORT_URL` environment variable
  (the Analytics page then shows an "Open Power BI dashboard" button).
