"""
MODULE 4: NAMED ENTITY RECOGNITION (NER)
========================================
WHY: Extract structured information (people, companies, locations, dates)
HOW: Use spaCy's pre-trained NER model
CONCEPT: Convert unstructured resume text into structured data

ENTITY TYPES:
  PERSON - Names of people
  ORG    - Company/organization names
  GPE    - Geopolitical entities (countries, cities)
  DATE   - Dates, times, durations
  PRODUCT- Product names
  EVENT  - Event names

RESUME EXTRACTION:
  Name        → PERSON (first entity)
  Companies   → ORG    (where you worked)
  Locations   → GPE    (where companies are)
  Dates       → DATE   (employment periods)
"""

import re
import spacy
from typing import List, Dict, Tuple

nlp = spacy.load("en_core_web_sm")

# Words that spaCy wrongly tags as ORG in resumes
_FALSE_ORG = {
    # Tech skills & frameworks
    'python','java','c','c++','c#','javascript','typescript','go','rust','php','ruby','swift',
    'kotlin','scala','r','matlab','sql','nosql','html','css',
    'tensorflow','pytorch','keras','sklearn','numpy','pandas','flask','fastapi','django',
    'react','angular','vue','node','express','spring','laravel','jquery','yolo','yolov8',
    'mysql','postgresql','postgres','mongodb','redis','elasticsearch','sqlite','firebase',
    'aws','gcp','azure','docker','kubernetes','terraform','ansible','jenkins','git','linux',
    'machine learning','deep learning','nlp','ai','ml','dl',
    # Resume section headers
    'profile','experience','education','skills','summary','objective',
    'projects','certifications','achievements','interests','references',
    'key projects','work experience','technical skills',
    # Degree terms
    'b.tech','m.tech','b.e','m.e','bsc','msc','bca','mca','phd','bachelor','master',
    'computer science','data science','information technology','engineering',
    # Job titles
    'engineer','developer','intern','manager','analyst','designer','architect',
    'software engineer','ml engineer','data scientist','software developer',
    # Common false positives
    'github','linkedin','leetcode','kaggle','stackoverflow',
    'part-time','full-time','internship','freelance',
}

# Company name signals — if any appear in the entity, it's likely a real org
_COMPANY_SIGNALS = re.compile(
    r'\b(corp|inc|ltd|llc|pvt|technologies|tech|systems|solutions|labs|studio|'
    r'agency|group|university|college|institute|school|academy)\b',
    re.IGNORECASE
)

# Pattern to extract companies from resume lines like "Role – Company (Date)"
_RESUME_COMPANY_PATTERN = re.compile(
    r'[–\-—]\s*([A-Z][A-Za-z0-9 &.,]+?)\s*\((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|\d{4})',
)

def _is_real_company(name: str) -> bool:
    """Return True if entity looks like a genuine company name."""
    # Reject multi-line entities (cross-section contamination)
    if '\n' in name:
        return False
    clean = name.strip()
    if len(clean) < 3:
        return False
    # Blocklist check (full string)
    if clean.lower() in _FALSE_ORG:
        return False
    # Starts with a degree prefix → education, not company
    _degree_prefixes = ('b.tech','m.tech','b.e','m.e','bsc','msc','bca','mca','phd',
                        'bachelor','master','b.sc','m.sc','b.s','m.s')
    if clean.lower().startswith(_degree_prefixes):
        return False
    # Contains parenthesis mid-string = likely a section header or degree name
    if '(' in clean:
        return False
    # Pure short uppercase = likely a skill acronym
    if clean.isupper() and len(clean) <= 4:
        return False
    # Contains job title words = not a company
    title_words = {'engineer', 'developer', 'intern', 'manager', 'analyst', 'designer'}
    if any(w in clean.lower() for w in title_words):
        return False
    # Reject things that look like project/system names
    if re.search(r'\b(system|platform|app|application|model|pipeline|detection|monitoring|prediction)\b',
                 clean, re.IGNORECASE):
        return False
    # Company signal words = definitely keep
    if _COMPANY_SIGNALS.search(clean):
        return True
    # Drop if every word is a known false org word
    words = [w.lower() for w in clean.split()]
    if all(w in _FALSE_ORG for w in words):
        return False
    return True


def _regex_extract_companies(text: str) -> List[str]:
    """Fallback: extract companies using resume's 'Role – Company (Date)' pattern."""
    matches = _RESUME_COMPANY_PATTERN.findall(text)
    return list(dict.fromkeys(m.strip() for m in matches))


def extract_entities(text: str) -> List[Tuple[str, str]]:
    """
    Extract all named entities from text

    Returns:
        List of (entity_text, entity_type) tuples
    """
    doc = nlp(text)
    return [(ent.text, ent.label_) for ent in doc.ents]


def get_entities_by_type(text: str) -> Dict[str, List[str]]:
    """
    Organize entities by type

    Returns:
        Dict like {'PERSON': ['John Doe'], 'ORG': ['Google', 'Stripe']}
    """
    doc = nlp(text)
    entities = {}

    for ent in doc.ents:
        if ent.label_ not in entities:
            entities[ent.label_] = []
        entities[ent.label_].append(ent.text)

    return entities


def extract_person(text: str) -> str:
    """Extract candidate name (first PERSON entity)"""
    doc = nlp(text)
    for ent in doc.ents:
        if ent.label_ == "PERSON":
            return ent.text
    return "Unknown"


def extract_organizations(text: str) -> List[str]:
    """
    Extract company names using NER + regex fallback.
    NER alone is unreliable on resume text, so regex anchors on
    the 'Role – Company (Date)' pattern as a high-precision source.
    """
    doc = nlp(text)
    ner_orgs = [ent.text for ent in doc.ents if ent.label_ == "ORG" and _is_real_company(ent.text)]
    regex_orgs = _regex_extract_companies(text)

    # Merge: prefer regex hits (more precise), supplement with filtered NER
    combined = list(dict.fromkeys(regex_orgs + ner_orgs))
    return combined


_FALSE_GPE = _FALSE_ORG | {
    'flask','react','node','django','spring','express','angular','vue',
    'swift','kotlin','scala','rust',
}

def extract_locations(text: str) -> List[str]:
    """Extract locations, filtered to remove tech terms wrongly tagged as places."""
    doc = nlp(text)
    locations = [
        ent.text for ent in doc.ents
        if ent.label_ == "GPE" and ent.text.lower() not in _FALSE_GPE
    ]
    return list(dict.fromkeys(locations))


def extract_dates(text: str) -> List[str]:
    """Extract all dates/time periods"""
    doc = nlp(text)
    dates = [ent.text for ent in doc.ents if ent.label_ == "DATE"]
    return dates


def extract_resume_profile(text: str) -> Dict:
    """
    Extract structured profile from resume

    Returns:
        Dict with candidate info (name, companies, locations, dates)
    """
    entities = get_entities_by_type(text)

    return {
        'name': extract_person(text),
        'companies': extract_organizations(text),
        'locations': extract_locations(text),       # uses filtered version
        'dates': entities.get('DATE', []),
        'products': entities.get('PRODUCT', []),
        'all_entities': entities,
    }


def extract_jd_requirements(text: str) -> Dict:
    """
    Extract requirements from job description

    Returns:
        Dict with JD info (company, location, required experience)
    """
    entities = get_entities_by_type(text)

    return {
        'company': entities.get('ORG', ['Not specified'])[0],
        'locations': entities.get('GPE', []),
        'mentioned_dates': entities.get('DATE', []),
        'all_entities': entities,
    }


# Test Example
if __name__ == "__main__":
    resume_text = """
    John Doe
    john.doe@email.com

    Senior Software Engineer at Google (2021-2024)
    Based in San Francisco, California

    Previously worked at Stripe in New York (2019-2021)
    Also worked at Amazon Web Services in Seattle

    Education: Stanford University
    """

    jd_text = """
    We are Google, based in Mountain View, California.
    Looking for a Software Engineer with 5+ years of experience.
    Work with teams in San Francisco and New York.
    """

    print("RESUME TEXT:")
    print(resume_text)
    print("\n" + "="*50)

    # 1. Extract entities
    print("\n1. ALL ENTITIES FROM RESUME:")
    entities = extract_entities(resume_text)
    for text, entity_type in entities:
        print(f"   {text:25} → {entity_type}")
    print("\n" + "="*50)

    # 2. Organize by type
    print("\n2. ENTITIES BY TYPE:")
    by_type = get_entities_by_type(resume_text)
    for entity_type, values in by_type.items():
        print(f"   {entity_type}: {values}")
    print("\n" + "="*50)

    # 3. Resume Profile
    print("\n3. RESUME PROFILE (STRUCTURED):")
    profile = extract_resume_profile(resume_text)
    for key, value in profile.items():
        if key != 'all_entities':
            print(f"   {key}: {value}")
    print("\n" + "="*50)

    # 4. JD Requirements
    print("\n4. JOB DESCRIPTION REQUIREMENTS:")
    requirements = extract_jd_requirements(jd_text)
    for key, value in requirements.items():
        if key != 'all_entities':
            print(f"   {key}: {value}")
