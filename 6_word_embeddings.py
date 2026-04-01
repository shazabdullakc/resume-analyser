"""
MODULE 6: WORD EMBEDDINGS & SEMANTIC SIMILARITY
===============================================
WHY: Understand meaning similarity (developer ≈ engineer, but developer ≠ banana)
HOW: Use pre-trained Word2Vec embeddings or sentence transformers
CONCEPT: Convert words/sentences to vectors; similar meanings = close vectors

WORD2VEC:
  - Each word → 300-dimensional vector
  - Trained on billions of words
  - Semantic relationships: king - man + woman ≈ queen

SENTENCE TRANSFORMERS (BETTER):
  - Entire sentences → vectors
  - Fine-tuned for semantic similarity
  - Works better for real text matching

COSINE SIMILARITY:
  - Measures angle between vectors (0 = opposite, 1 = identical)
  - Better than distance metrics for high-dimensional spaces
"""

from typing import List, Dict, Tuple
import numpy as np
from sklearn.metrics.pairwise import cosine_similarity
import warnings

warnings.filterwarnings('ignore')

# Try to use sentence-transformers (recommended)
try:
    from sentence_transformers import SentenceTransformer

    # Use a small, fast model
    model = SentenceTransformer('all-MiniLM-L6-v2')
    USE_SENTENCE_TRANSFORMER = True
except ImportError:
    print("Installing sentence-transformers... (one-time)")
    import subprocess
    subprocess.run(["pip", "install", "sentence-transformers"])
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer('all-MiniLM-L6-v2')
    USE_SENTENCE_TRANSFORMER = True


def get_sentence_embeddings(texts: List[str]) -> np.ndarray:
    """
    Convert sentences to embeddings (vectors)

    Returns:
        Array of shape (len(texts), 384)
    """
    embeddings = model.encode(texts, convert_to_numpy=True)
    return embeddings


def semantic_similarity(text1: str, text2: str) -> float:
    """
    Calculate semantic similarity between two texts

    Returns:
        Similarity score (0-1)
    """
    embeddings = get_sentence_embeddings([text1, text2])
    similarity = cosine_similarity(embeddings[0:1], embeddings[1:2])[0][0]
    return similarity


def find_similar_sentences(query: str, corpus: List[str], top_k=3) -> List[Tuple[str, float]]:
    """
    Find most similar sentences in corpus to query

    Returns:
        List of (sentence, similarity_score) tuples
    """
    # Get embeddings
    query_embedding = get_sentence_embeddings([query])
    corpus_embeddings = get_sentence_embeddings(corpus)

    # Calculate similarities
    similarities = cosine_similarity(query_embedding, corpus_embeddings)[0]

    # Get top-k
    top_indices = np.argsort(similarities)[::-1][:top_k]
    results = [(corpus[i], similarities[i]) for i in top_indices]

    return results


def analyze_skill_match(resume_skills: List[str], jd_skills: List[str]) -> Dict:
    """
    Analyze skill overlap considering synonyms

    Example:
        resume_skills = ['Python Developer', 'ML Engineer']
        jd_skills = ['Python Programmer', 'Data Scientist']
        Returns high match even though not exact matches
    """
    results = {
        'exact_matches': [],
        'semantic_matches': [],  # Match with similarity > 0.7
        'unmatched_jd_skills': [],
    }

    for jd_skill in jd_skills:
        best_match = None
        best_score = 0

        for resume_skill in resume_skills:
            score = semantic_similarity(resume_skill, jd_skill)
            if score > best_score:
                best_score = score
                best_match = resume_skill

        if best_match:
            if best_score > 0.95:  # Exact match
                results['exact_matches'].append((best_match, jd_skill, best_score))
            elif best_score > 0.7:  # Semantic match
                results['semantic_matches'].append((best_match, jd_skill, best_score))
            else:
                results['unmatched_jd_skills'].append(jd_skill)
        else:
            results['unmatched_jd_skills'].append(jd_skill)

    return results


def calculate_resume_jd_semantic_match(resume_text: str, jd_text: str) -> float:
    """
    Overall semantic similarity between resume and job description

    Returns:
        Similarity score (0-1)
    """
    # Split into sentences for better granularity
    resume_sents = resume_text.split('\n')
    jd_sents = jd_text.split('\n')

    # Filter empty sentences
    resume_sents = [s.strip() for s in resume_sents if s.strip()]
    jd_sents = [s.strip() for s in jd_sents if s.strip()]

    if not resume_sents or not jd_sents:
        return 0.0

    # Get embeddings
    resume_embeddings = get_sentence_embeddings(resume_sents)
    jd_embeddings = get_sentence_embeddings(jd_sents)

    # Calculate average maximum similarity
    # For each resume sentence, find best match in JD
    matches = []
    for resume_emb in resume_embeddings:
        similarities = cosine_similarity([resume_emb], jd_embeddings)[0]
        matches.append(np.max(similarities))

    return np.mean(matches) if matches else 0.0


def get_embeddings_info() -> Dict:
    """Get info about loaded embeddings model"""
    return {
        'model': 'all-MiniLM-L6-v2' if USE_SENTENCE_TRANSFORMER else 'word2vec-google-news-300',
        'type': 'Sentence Transformer' if USE_SENTENCE_TRANSFORMER else 'Word2Vec',
        'vector_size': 384 if USE_SENTENCE_TRANSFORMER else 300,
        'description': 'Fast & lightweight sentence embeddings for semantic similarity',
    }


# Test Example
if __name__ == "__main__":
    print("MODEL INFO:")
    info = get_embeddings_info()
    for key, value in info.items():
        print(f"  {key}: {value}")
    print("\n" + "="*50)

    # 1. Simple semantic similarity
    print("\n1. SEMANTIC SIMILARITY (word meanings):")
    tests = [
        ("software developer", "software engineer"),
        ("python", "javascript"),
        ("machine learning", "deep learning"),
        ("developer", "banana"),  # Should be low
    ]

    for text1, text2 in tests:
        sim = semantic_similarity(text1, text2)
        print(f"   '{text1}' vs '{text2}': {sim:.2%}")
    print("\n" + "="*50)

    # 2. Sentence similarity
    print("\n2. FULL TEXT SEMANTIC MATCH:")
    resume_sample = """
    I am a Python developer with 5 years of experience.
    I have worked with Django, FastAPI, and PostgreSQL.
    I am skilled in API development and database design.
    """

    jd_sample = """
    We are looking for a Python engineer with strong backend skills.
    Experience with web frameworks like Flask or Django required.
    Knowledge of relational databases is essential.
    """

    match = calculate_resume_jd_semantic_match(resume_sample, jd_sample)
    print(f"   Semantic Match: {match:.2%}")
    print("\n" + "="*50)

    # 3. Skill matching with synonyms
    print("\n3. SKILL MATCHING (handles synonyms):")
    resume_skills = ["Python Developer", "API Design", "Database Design"]
    jd_skills = ["Python Engineer", "REST API", "SQL"]

    skill_match = analyze_skill_match(resume_skills, jd_skills)
    print(f"   Exact Matches: {len(skill_match['exact_matches'])}")
    for resume, jd, score in skill_match['exact_matches']:
        print(f"     {resume} ≈ {jd} ({score:.2%})")

    print(f"   Semantic Matches: {len(skill_match['semantic_matches'])}")
    for resume, jd, score in skill_match['semantic_matches']:
        print(f"     {resume} ≈ {jd} ({score:.2%})")

    print(f"   Unmatched: {skill_match['unmatched_jd_skills']}")
