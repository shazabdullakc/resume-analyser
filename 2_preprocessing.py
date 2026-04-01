"""
MODULE 2: TEXT PREPROCESSING
============================
WHY: Clean text for NLP processing (remove noise, standardize format)
HOW: Lowercase, remove special chars, extra whitespace, tokenize
CONCEPT: Standardized input improves all downstream NLP tasks
"""

import re
from typing import List
import nltk
from nltk.tokenize import word_tokenize, sent_tokenize

# Download required NLTK data (run once)
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')


def remove_special_characters(text: str) -> str:
    """Remove special characters but keep alphanumeric and spaces"""
    # Keep letters, numbers, spaces, hyphens (for multi-word skills)
    text = re.sub(r'[^a-zA-Z0-9\s\-]', '', text)
    return text


def remove_extra_whitespace(text: str) -> str:
    """Remove multiple spaces, tabs, newlines"""
    # Replace multiple whitespaces with single space
    text = re.sub(r'\s+', ' ', text)
    return text.strip()


def lowercase_text(text: str) -> str:
    """Convert to lowercase for standardization"""
    return text.lower()


def tokenize_text(text: str) -> List[str]:
    """
    Split text into words (tokens)
    Important: Preserves hyphenated words like "machine-learning"
    """
    return word_tokenize(text)


def sentence_tokenize(text: str) -> List[str]:
    """Split text into sentences"""
    return sent_tokenize(text)


def preprocess_text(text: str, remove_special=True, lowercase=True) -> str:
    """
    Full preprocessing pipeline

    Args:
        text: Raw text to preprocess
        remove_special: Remove special characters (keep for structure)
        lowercase: Convert to lowercase

    Returns:
        str: Cleaned text
    """
    # Step 1: Remove URLs and emails (optional but common)
    text = re.sub(r'http\S+|www\S+|[\w\.-]+@[\w\.-]+\.\w+', '', text)

    # Step 2: Lowercase
    if lowercase:
        text = lowercase_text(text)

    # Step 3: Remove special characters
    if remove_special:
        text = remove_special_characters(text)

    # Step 4: Remove extra whitespace
    text = remove_extra_whitespace(text)

    return text


def get_tokens(text: str, remove_special=True) -> List[str]:
    """Get word tokens from text"""
    cleaned = preprocess_text(text, remove_special=remove_special)
    return tokenize_text(cleaned)


def get_sentences(text: str) -> List[str]:
    """Get sentences from text (before heavy cleaning)"""
    return sentence_tokenize(text)


# Test Example
if __name__ == "__main__":
    sample_text = """
    JOHN DOE (john.doe@email.com)

    Senior Software Engineer @ Google Inc.

    Developed Python web-applications using FastAPI.
    Managed AWS EC2 instances  &   reduced costs by 40%!!!
    """

    print("ORIGINAL TEXT:")
    print(sample_text)
    print("\n" + "="*50)

    cleaned = preprocess_text(sample_text)
    print("\nCLEANED TEXT:")
    print(cleaned)
    print("\n" + "="*50)

    tokens = get_tokens(sample_text)
    print("\nTOKENS (words):")
    print(tokens[:20])  # Show first 20
    print("\n" + "="*50)

    sentences = get_sentences(sample_text)
    print("\nSENTENCES:")
    for sent in sentences:
        print(f"  - {sent}")
