"""
MODULE 5: TF-IDF KEYWORD MATCHING
=================================
WHY: Find important keywords and gaps between resume and job description
HOW: Use scikit-learn TF-IDF vectorizer + cosine similarity
CONCEPT: Words that appear frequently in ONE document but not the other are important

TF-IDF FORMULA:
  TF (Term Frequency) = How often word appears in THIS document
  IDF (Inverse Document Frequency) = How rare is this word across ALL documents
  TF-IDF = TF * IDF (common words get low scores, unique important words get high)

EXAMPLE:
  "Python" appears in resume and JD → medium importance
  "React" appears only in JD → HIGH importance (you're missing it!)
  "the" appears everywhere → LOW importance (noise)
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from typing import Dict, List, Tuple
import numpy as np


def get_tfidf_vectors(documents: List[str]) -> Tuple[np.ndarray, TfidfVectorizer]:
    """
    Convert documents to TF-IDF vectors

    Args:
        documents: List of text documents

    Returns:
        Tuple of (vectors, vectorizer object)
    """
    # Create vectorizer (max_features limits vocabulary to prevent noise)
    # max_df=1.0 so it works with single-document calls too
    vectorizer = TfidfVectorizer(
        max_features=500,
        stop_words='english',
        min_df=1,
        max_df=1.0,
        ngram_range=(1, 2),
    )

    vectors = vectorizer.fit_transform(documents)
    return vectors, vectorizer


def get_tfidf_scores(text: str, vectorizer: TfidfVectorizer) -> Dict[str, float]:
    """
    Get TF-IDF scores for a single document

    Returns:
        Dict mapping words to their TF-IDF scores
    """
    vector = vectorizer.transform([text])
    feature_names = vectorizer.get_feature_names_out()
    scores = vector.toarray()[0]

    # Create word → score mapping
    word_scores = {feature_names[i]: scores[i] for i in range(len(feature_names)) if scores[i] > 0}

    # Sort by score (highest first)
    return dict(sorted(word_scores.items(), key=lambda x: x[1], reverse=True))


def find_tfidf_similarity(resume_text: str, jd_text: str) -> float:
    """
    Calculate TF-IDF similarity between resume and job description

    Returns:
        Similarity score (0 = nothing in common, 1 = identical)
    """
    vectors, _ = get_tfidf_vectors([resume_text, jd_text])
    similarity = cosine_similarity(vectors[0:1], vectors[1:2])[0][0]
    return similarity


def find_missing_keywords(resume_text: str, jd_text: str, top_n=15) -> Dict[str, List[str]]:
    """
    Find keywords in JD that are MISSING from resume

    Returns:
        Dict with 'missing' (in JD but not resume) and 'matching' keywords
    """
    # Get TF-IDF for both
    vectors, vectorizer = get_tfidf_vectors([resume_text, jd_text])
    feature_names = vectorizer.get_feature_names_out()

    resume_vector = vectors[0].toarray()[0]
    jd_vector = vectors[1].toarray()[0]

    resume_keywords = set(feature_names[i] for i in range(len(feature_names)) if resume_vector[i] > 0)
    jd_keywords = set(feature_names[i] for i in range(len(feature_names)) if jd_vector[i] > 0)

    missing = jd_keywords - resume_keywords
    matching = jd_keywords & resume_keywords

    # Score the missing keywords by their JD importance
    jd_scores = get_tfidf_scores(jd_text, vectorizer)
    missing_scored = {word: jd_scores.get(word, 0) for word in missing}
    missing_sorted = sorted(missing_scored.items(), key=lambda x: x[1], reverse=True)

    return {
        'missing_keywords': [word for word, _ in missing_sorted[:top_n]],
        'matching_keywords': list(matching)[:top_n],
        'missing_count': len(missing),
        'matching_count': len(matching),
    }


def get_top_resume_keywords(resume_text: str, top_n=20) -> List[Tuple[str, float]]:
    """Get top keywords from resume by TF-IDF score"""
    vectors, vectorizer = get_tfidf_vectors([resume_text])
    scores = get_tfidf_scores(resume_text, vectorizer)
    return list(scores.items())[:top_n]


def get_top_jd_keywords(jd_text: str, top_n=20) -> List[Tuple[str, float]]:
    """Get top keywords from job description by TF-IDF score"""
    vectors, vectorizer = get_tfidf_vectors([jd_text])
    scores = get_tfidf_scores(jd_text, vectorizer)
    return list(scores.items())[:top_n]


def analyze_keyword_match(resume_text: str, jd_text: str) -> Dict:
    """
    Complete keyword analysis

    Returns:
        Dict with similarity score, missing keywords, matching keywords
    """
    similarity = find_tfidf_similarity(resume_text, jd_text)
    keyword_gaps = find_missing_keywords(resume_text, jd_text)
    resume_keywords = get_top_resume_keywords(resume_text, top_n=10)
    jd_keywords = get_top_jd_keywords(jd_text, top_n=10)

    return {
        'tfidf_similarity': similarity,
        'resume_top_keywords': resume_keywords,
        'jd_top_keywords': jd_keywords,
        'missing_keywords': keyword_gaps['missing_keywords'],
        'matching_keywords': keyword_gaps['matching_keywords'],
        'coverage': keyword_gaps['matching_count'] / (keyword_gaps['matching_count'] + keyword_gaps['missing_count'])
        if (keyword_gaps['matching_count'] + keyword_gaps['missing_count']) > 0 else 0,
    }


# Test Example
if __name__ == "__main__":
    resume = """
    Senior Python developer with 5 years experience.
    Expertise in FastAPI, Django, and PostgreSQL.
    Worked with AWS EC2 and S3.
    Strong in backend development and API design.
    """

    jd = """
    Looking for Python developer with FastAPI experience.
    Must know PostgreSQL and AWS.
    Experience with Docker and Kubernetes required.
    Strong API design and REST principles.
    """

    print("RESUME:")
    print(resume)
    print("\n" + "="*50)

    print("\nJOB DESCRIPTION:")
    print(jd)
    print("\n" + "="*50)

    # 1. TF-IDF Similarity
    print("\n1. TF-IDF KEYWORD SIMILARITY:")
    similarity = find_tfidf_similarity(resume, jd)
    print(f"   Similarity: {similarity:.2%}")
    print("\n" + "="*50)

    # 2. Top Keywords
    print("\n2. TOP KEYWORDS IN RESUME:")
    resume_kw = get_top_resume_keywords(resume, top_n=10)
    for word, score in resume_kw:
        print(f"   {word:20} → {score:.3f}")

    print("\n3. TOP KEYWORDS IN JD:")
    jd_kw = get_top_jd_keywords(jd, top_n=10)
    for word, score in jd_kw:
        print(f"   {word:20} → {score:.3f}")
    print("\n" + "="*50)

    # 3. Missing Keywords
    print("\n4. MISSING KEYWORDS (in JD but not resume):")
    gaps = find_missing_keywords(resume, jd)
    print(f"   Missing: {gaps['missing_keywords']}")
    print(f"   Matching: {gaps['matching_keywords']}")
    print(f"   Coverage: {len(gaps['matching_keywords'])}/{len(gaps['matching_keywords']) + len(gaps['missing_keywords'])} ({gaps['matching_count']/(gaps['matching_count']+gaps['missing_count']):.1%})")
    print("\n" + "="*50)

    # 4. Full Analysis
    print("\n5. FULL ANALYSIS:")
    analysis = analyze_keyword_match(resume, jd)
    print(f"   Similarity: {analysis['tfidf_similarity']:.2%}")
    print(f"   Keyword Coverage: {analysis['coverage']:.1%}")
    print(f"   Missing Skills: {analysis['missing_keywords']}")
