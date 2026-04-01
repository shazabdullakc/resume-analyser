"""
CORE MATCHER — Combines all 7 NLP modules
==========================================
Imports use importlib because filenames start with digits.
"""

import importlib, sys
from pathlib import Path
from typing import Dict, List
import warnings
warnings.filterwarnings('ignore')

# ── dynamic imports for digit-prefixed filenames ──
def _load(filename, alias):
    spec = importlib.util.spec_from_file_location(alias, Path(__file__).parent / filename)
    mod  = importlib.util.module_from_spec(spec)
    sys.modules[alias] = mod
    spec.loader.exec_module(mod)
    return mod

_ext   = _load("1_text_extraction.py",    "text_extraction")
_pre   = _load("2_preprocessing.py",      "preprocessing")
_pos   = _load("3_pos_tagging.py",        "pos_tagging")
_ner   = _load("4_ner_extraction.py",     "ner_extraction")
_tfidf = _load("5_tfidf_keywords.py",     "tfidf_keywords")
_emb   = _load("6_word_embeddings.py",    "word_embeddings")
_dep   = _load("7_dependency_parsing.py", "dependency_parsing")


# ── public API ──────────────────────────────────

def extract_text(path_or_obj) -> str:
    return _ext.extract_text(path_or_obj)

def extract_resume_profile(text: str) -> Dict:
    return _ner.extract_resume_profile(text)

def extract_jd_requirements(text: str) -> Dict:
    return _ner.extract_jd_requirements(text)

def analyze_keyword_match(resume: str, jd: str) -> Dict:
    return _tfidf.analyze_keyword_match(resume, jd)

def semantic_match(resume: str, jd: str) -> float:
    return _emb.calculate_resume_jd_semantic_match(resume, jd)

def analyze_skill_match(resume_skills: List[str], jd_skills: List[str]) -> Dict:
    return _emb.analyze_skill_match(resume_skills, jd_skills)

def pos_analysis(text: str) -> Dict:
    return _pos.extract_pos_by_category(text)

def noun_chunks(text: str) -> List[str]:
    return _pos.extract_noun_chunks(text)

def dep_analysis(sentences: List[str]) -> Dict:
    return _dep.analyze_resume_bullets(sentences)


def match_resume_to_jd(resume_text: str, jd_text: str) -> Dict:
    """
    Main function — runs all 7 NLP modules and returns full analysis.
    """
    # 1. Preprocess
    resume_clean = _pre.preprocess_text(resume_text, lowercase=False)
    jd_clean     = _pre.preprocess_text(jd_text,     lowercase=False)

    # 2. NER — structured profile
    resume_profile  = extract_resume_profile(resume_text)
    jd_requirements = extract_jd_requirements(jd_text)

    # 3. POS — verbs & skill noun-chunks
    resume_pos    = pos_analysis(resume_clean)
    resume_skills = noun_chunks(resume_clean)[:20]
    jd_skills     = noun_chunks(jd_clean)[:20]

    # 4. TF-IDF — keyword overlap & gaps
    kw = analyze_keyword_match(resume_clean, jd_clean)

    # 5 & 6. Embeddings — semantic similarity + synonym-aware skill match
    sem_score  = semantic_match(resume_clean, jd_clean)
    skill_match = analyze_skill_match(resume_skills, jd_skills)

    # 7. Dependency parsing — achievement extraction
    sentences    = _pre.get_sentences(resume_text)
    dep_result   = dep_analysis(sentences)

    # ── final weighted score ──
    keyword_score = kw['tfidf_similarity']
    coverage      = kw['coverage']
    final_score   = min(1.0, 0.35 * keyword_score + 0.40 * sem_score + 0.25 * coverage)

    if final_score >= 0.85:   label, msg = "Strong Match",  "You're a great fit. Apply now!"
    elif final_score >= 0.70: label, msg = "Good Match",    "Solid fit. Address a few gaps."
    elif final_score >= 0.55: label, msg = "Moderate Match","Foundational fit, some gaps."
    else:                     label, msg = "Low Match",     "Gain more experience first."

    return {
        # scores
        'match_score':    final_score,
        'keyword_score':  keyword_score,
        'semantic_score': sem_score,
        'coverage':       coverage,
        'label':          label,
        'message':        msg,
        # candidate
        'candidate_name':     resume_profile.get('name', 'Unknown'),
        'candidate_companies': resume_profile.get('companies', []),
        'candidate_locations': resume_profile.get('locations', []),
        'resume_skills':       resume_skills,
        'action_verbs':        resume_pos.get('VERBS', []),
        'achievements':        dep_result.get('achievements', []),
        # job
        'job_company':    jd_requirements.get('company', 'Unknown'),
        'job_locations':  jd_requirements.get('locations', []),
        'required_skills': jd_skills,
        # gaps
        'missing_keywords':  kw['missing_keywords'],
        'matching_keywords': kw['matching_keywords'],
        'exact_skill_matches':    skill_match.get('exact_matches', []),
        'semantic_skill_matches': skill_match.get('semantic_matches', []),
        'unmatched_skills':       skill_match.get('unmatched_jd_skills', []),
        # keywords
        'resume_top_keywords': kw.get('resume_top_keywords', []),
        'jd_top_keywords':     kw.get('jd_top_keywords', []),
    }
