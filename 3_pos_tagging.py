"""
MODULE 3: POS TAGGING (Part-of-Speech)
======================================
WHY: Identify grammatical role of each word (noun, verb, adj, etc.)
HOW: Use spaCy's pre-trained POS tagger
CONCEPT: Extract meaningful words (skills=nouns, actions=verbs) by grammar

GRAMMAR ROLES:
  NOUN   - person, place, thing (skills, companies, concepts)
  VERB   - action words (developed, led, managed)
  ADJ    - descriptive words (senior, experienced)
  PRON   - pronouns (I, you, he)
  DET    - articles (a, the)
  ADP    - prepositions (in, at, for)
  CCONJ  - conjunctions (and, or)
  PUNCT  - punctuation (., !, ?)

IMPORTANCE FOR RESUME:
  - Verbs = What you DID (achievements)
  - Nouns = What you DID it WITH (skills, tools)
  - Adjectives = HOW you did it (senior, lead, efficient)
"""

import spacy
from typing import List, Dict, Tuple
from collections import Counter

# Load spaCy English model
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Downloading spaCy model... (first run only)")
    import subprocess
    subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"])
    nlp = spacy.load("en_core_web_sm")


def pos_tag_text(text: str) -> List[Tuple[str, str]]:
    """
    Tag each word with its part-of-speech

    Returns:
        List of (word, pos_tag) tuples
    """
    doc = nlp(text)
    return [(token.text, token.pos_) for token in doc]


def extract_verbs(text: str) -> List[str]:
    """
    Extract action verbs from text

    WHY: Verbs show what you ACCOMPLISHED
    EXAMPLE: developed, led, managed, optimized, built
    """
    doc = nlp(text)
    verbs = [token.text for token in doc if token.pos_ == "VERB"]
    return verbs


def extract_nouns(text: str) -> List[str]:
    """
    Extract nouns from text

    WHY: Nouns are skills, tools, concepts, technologies
    EXAMPLE: Python, API, microservice, team, application
    """
    doc = nlp(text)
    nouns = [token.text for token in doc if token.pos_ == "NOUN"]
    return nouns


def extract_noun_chunks(text: str) -> List[str]:
    """
    Extract noun phrases (multi-word nouns)

    WHY: Skills are often multi-word (machine learning, AWS EC2)
    BETTER THAN: Single nouns because "machine learning" is one concept
    """
    doc = nlp(text)
    # Filter out very short chunks
    chunks = [chunk.text for chunk in doc.noun_chunks if len(chunk.text.split()) > 0]
    return chunks


def extract_pos_by_category(text: str) -> Dict[str, List[str]]:
    """
    Extract and categorize all words by POS

    Returns:
        Dict with categories as keys and word lists as values
    """
    doc = nlp(text)

    categories = {
        'VERBS': [],      # Actions
        'NOUNS': [],      # Skills, objects, concepts
        'ADJECTIVES': [], # Descriptors
        'ENTITIES': [],   # Named entities (covered in next module)
    }

    for token in doc:
        if token.pos_ == "VERB":
            categories['VERBS'].append(token.text)
        elif token.pos_ == "NOUN":
            categories['NOUNS'].append(token.text)
        elif token.pos_ == "ADJ":
            categories['ADJECTIVES'].append(token.text)

    return categories


def get_word_frequencies(text: str, pos_filter=None) -> Counter:
    """
    Get frequency of words, optionally filtered by POS

    Args:
        text: Input text
        pos_filter: Filter by POS (e.g., "NOUN", "VERB")

    Returns:
        Counter object with word frequencies
    """
    doc = nlp(text)
    words = []

    for token in doc:
        # Skip stopwords (the, a, is, etc.) - they're noise
        if token.is_stop:
            continue
        # Filter by POS if specified
        if pos_filter and token.pos_ != pos_filter:
            continue
        # Skip punctuation
        if not token.is_punct:
            words.append(token.text.lower())

    return Counter(words)


def analyze_resume_text(text: str) -> Dict:
    """
    Complete POS analysis of resume text

    Returns structured insights about the resume
    """
    pos_by_cat = extract_pos_by_category(text)
    verb_freq = get_word_frequencies(text, pos_filter="VERB")
    noun_freq = get_word_frequencies(text, pos_filter="NOUN")

    return {
        'all_pos': pos_by_cat,
        'verbs': extract_verbs(text),
        'top_verbs': verb_freq.most_common(10),
        'nouns': extract_nouns(text),
        'top_nouns': noun_freq.most_common(10),
        'noun_chunks': extract_noun_chunks(text),
    }


# Test Example
if __name__ == "__main__":
    sample_text = """
    Developed Python web applications using FastAPI.
    Managed a team of 5 engineers.
    Led optimization of AWS infrastructure.
    Built scalable microservices on Kubernetes.
    Improved system performance by 40%.
    """

    print("SAMPLE TEXT:")
    print(sample_text)
    print("\n" + "="*50)

    # 1. POS Tags
    print("\n1. POS TAGS (word → grammatical role):")
    tags = pos_tag_text(sample_text)
    for word, pos in tags[:15]:
        print(f"   {word:15} → {pos}")
    print("\n" + "="*50)

    # 2. Extract Verbs
    print("\n2. ACTION VERBS (what you did):")
    verbs = extract_verbs(sample_text)
    print(f"   {verbs}")
    print("\n" + "="*50)

    # 3. Extract Nouns
    print("\n3. NOUNS (skills, objects, concepts):")
    nouns = extract_nouns(sample_text)
    print(f"   {nouns}")
    print("\n" + "="*50)

    # 4. Noun Chunks
    print("\n4. NOUN PHRASES (multi-word skills):")
    chunks = extract_noun_chunks(sample_text)
    print(f"   {chunks}")
    print("\n" + "="*50)

    # 5. Full Analysis
    print("\n5. FULL ANALYSIS:")
    analysis = analyze_resume_text(sample_text)
    print(f"   Top Verbs: {analysis['top_verbs']}")
    print(f"   Top Nouns: {analysis['top_nouns']}")
