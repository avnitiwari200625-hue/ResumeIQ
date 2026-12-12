"""Glue code: runs every analysis module in order and returns one result dict."""
from datetime import datetime

from modules.career_analysis import analyze_career_field
from modules.keyword_analysis import (content_observations, extract_entities, keyword_frequency,
                                      repeated_terms, tfidf_keywords)
from modules.pdf_parser import ResumeParseError, extract_text_from_pdf
from modules.resume_evaluation import evaluate_resume
from modules.resume_structure import detect_sections, extract_contact_info, section_status
from modules.skill_extraction import category_counts, extract_skills
from modules.text_preprocessing import clean_text


def analyze_resume_text(text: str, career_field: str) -> dict:
    cleaned = clean_text(text)
    if not cleaned:
        raise ResumeParseError("No text was found in the resume.")

    contact = extract_contact_info(cleaned)
    sections = detect_sections(cleaned)
    status = section_status(sections)
    skills = extract_skills(cleaned)
    career = analyze_career_field([s["skill"] for s in skills], career_field)
    quality = evaluate_resume(cleaned, sections, contact, status)

    # Keep the person's own name out of keyword statistics.
    name_terms = (contact["name"] or "").lower().replace(".", " ").split()
    tfidf = tfidf_keywords(cleaned, exclude_terms=name_terms)
    frequency = keyword_frequency(cleaned, exclude_terms=name_terms)
    repeated = repeated_terms(cleaned, exclude_terms=name_terms)
    word_count = len(cleaned.split())
    measurable = quality["criteria"][4]["details"]["measurable_lines"]

    warnings = []
    if not any(status.values()):
        warnings.append("No standard section headings (Education, Skills, Projects...) were detected, "
                        "so most scores will be low. Check that headings are on their own line.")
    if not skills:
        warnings.append("No skills from the skill dictionary were detected.")
    if word_count < 100:
        warnings.append("The resume is very short; results may not be meaningful.")

    return {
        "analyzed_at": datetime.now().isoformat(timespec="seconds"),
        "career_field": career_field,
        "text": cleaned,
        "word_count": word_count,
        "contact": contact,
        "sections": sections,
        "section_status": status,
        "skills": skills,
        "category_counts": category_counts(skills),
        "career": career,
        "quality": quality,
        "tfidf": tfidf,
        "frequency": frequency,
        "repeated": repeated,
        "entities": extract_entities(cleaned),
        "observations": content_observations(word_count, skills, tfidf, repeated, measurable),
        "warnings": warnings,
    }


def analyze_pdf(file_bytes: bytes, career_field: str) -> dict:
    parsed = extract_text_from_pdf(file_bytes)
    analysis = analyze_resume_text(parsed.text, career_field)
    analysis["page_count"] = parsed.page_count
    return analysis
