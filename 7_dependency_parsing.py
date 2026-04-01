"""
MODULE 7: DEPENDENCY PARSING
============================
WHY: Extract relationships between words (who did what, how much, for how long)
HOW: Use spaCy's dependency parser
CONCEPT: Understand grammatical relationships to extract structured facts

DEPENDENCY TYPES:
  nsubj    - Nominal subject (main noun doing action)
  obj      - Direct object (what received the action)
  nmod     - Noun modifier (descriptive info about noun)
  nmod:tmod- Temporal modifier (time duration)
  amod     - Adjective modifier (descriptive)
  nummod   - Numeric modifier (numbers)

RESUME EXAMPLES:
  "Managed a team of 10 engineers for 3 years"
    Managed (ROOT) → team (obj) → 10 (nummod) → engineers → 3 years (nmod:tmod)
    Extracted fact: action=managed, object=team, size=10, duration=3 years

  "Led optimization of AWS infrastructure"
    Led (ROOT) → optimization (obj) → AWS infrastructure (nmod)
    Extracted fact: action=led, target=optimization, tool=AWS
"""

import spacy
from typing import Dict, List, Tuple
import re

nlp = spacy.load("en_core_web_sm")


def parse_dependencies(text: str) -> List[Dict]:
    """
    Extract all dependencies from text

    Returns:
        List of dicts with dependency info
    """
    doc = nlp(text)
    dependencies = []

    for token in doc:
        dependencies.append({
            'word': token.text,
            'dep': token.dep_,          # dependency type
            'pos': token.pos_,          # part of speech
            'parent': token.head.text,  # parent word
            'children': [child.text for child in token.children],
        })

    return dependencies


def extract_subject_verb_object(text: str) -> List[Dict]:
    """
    Extract subject-verb-object triplets (who did what to what)

    Returns:
        List of triplets
    """
    doc = nlp(text)
    triplets = []

    for sentence in doc.sents:
        subject = None
        verb = None
        obj = None

        for token in sentence:
            if token.dep_ == "nsubj" and token.pos_ in ["NOUN", "PROPN"]:
                subject = token.text
            elif token.pos_ == "VERB":
                verb = token.text
            elif token.dep_ in ["obj", "attr"]:
                obj = token.text

        if subject and verb:
            triplets.append({
                'subject': subject,
                'action': verb,
                'object': obj,
                'sentence': sentence.text,
            })

    return triplets


def extract_numeric_facts(text: str) -> List[Dict]:
    """
    Extract facts with numbers (team size, years, percentages)

    Example: "Managed a team of 10 engineers" → {'number': 10, 'unit': 'engineers'}
    """
    doc = nlp(text)
    numeric_facts = []

    for token in doc:
        if token.pos_ == "NUM" or token.like_num:
            # Get parent noun (what the number describes)
            parent = token.head
            while parent.pos_ not in ["NOUN", "PROPN"] and parent.dep_ != "ROOT":
                parent = parent.head

            numeric_facts.append({
                'number': token.text,
                'describes': parent.text,
                'context': token.sent.text,
            })

    return numeric_facts


def extract_achievements(text: str) -> List[Dict]:
    """
    Extract achievement facts from resume bullets

    Looks for patterns like:
    - "Improved X by Y%"
    - "Reduced X to Y"
    - "Increased X by Y"
    - "Built/Created X"
    """
    doc = nlp(text)
    achievements = []

    achievement_verbs = {'improved', 'increased', 'reduced', 'decreased', 'built', 'created',
                        'developed', 'optimized', 'deployed', 'launched', 'achieved'}

    for sent in doc.sents:
        sent_lower = sent.text.lower()

        # Check if sentence contains achievement verb
        if any(verb in sent_lower for verb in achievement_verbs):
            # Extract key info
            for token in sent:
                if token.lemma_ in achievement_verbs:
                    obj = None
                    metric = None

                    # Find object of the achievement
                    for child in token.children:
                        if child.dep_ in ["obj", "attr"]:
                            obj = child.text
                        elif child.dep_ in ["obl"]:
                            metric = child.text

                    achievements.append({
                        'action': token.text,
                        'target': obj,
                        'metric': metric,
                        'full_sentence': sent.text,
                    })

    return achievements


def extract_experience_duration(text: str) -> List[Dict]:
    """
    Extract experience durations from text

    Looks for patterns like "5+ years", "3 years", "2020-2024"
    """
    doc = nlp(text)
    durations = []

    # Pattern matching for durations
    import re
    duration_pattern = r'(\d+)\+?\s*(year|month|week)s?'

    for match in re.finditer(duration_pattern, text, re.IGNORECASE):
        durations.append({
            'amount': match.group(1),
            'unit': match.group(2).lower(),
            'text': match.group(0),
        })

    return durations


def analyze_resume_bullets(bullets: List[str]) -> Dict:
    """
    Analyze multiple resume bullets for achievements and facts

    Args:
        bullets: List of resume bullet points

    Returns:
        Structured analysis
    """
    all_achievements = []
    all_triplets = []
    all_durations = []

    for bullet in bullets:
        achievements = extract_achievements(bullet)
        triplets = extract_subject_verb_object(bullet)
        durations = extract_experience_duration(bullet)

        all_achievements.extend(achievements)
        all_triplets.extend(triplets)
        all_durations.extend(durations)

    return {
        'achievements': all_achievements,
        'subject_verb_object': all_triplets,
        'durations': all_durations,
        'total_bullets': len(bullets),
    }


# Test Example
if __name__ == "__main__":
    resume_bullets = [
        "Managed a team of 10 engineers for 3 years",
        "Improved system performance by 40% using optimization techniques",
        "Built and deployed microservices on AWS infrastructure",
        "Reduced API latency from 500ms to 50ms",
    ]

    print("RESUME BULLETS:")
    for i, bullet in enumerate(resume_bullets, 1):
        print(f"  {i}. {bullet}")
    print("\n" + "="*50)

    # 1. Subject-Verb-Object
    print("\n1. SUBJECT-VERB-OBJECT (who did what):")
    for bullet in resume_bullets:
        triplets = extract_subject_verb_object(bullet)
        for triplet in triplets:
            print(f"   {triplet['subject']} → {triplet['action']} → {triplet['object']}")
    print("\n" + "="*50)

    # 2. Numeric Facts
    print("\n2. NUMERIC FACTS (numbers and what they describe):")
    for bullet in resume_bullets:
        facts = extract_numeric_facts(bullet)
        for fact in facts:
            print(f"   {fact['number']} {fact['describes']} | {fact['context'][:50]}")
    print("\n" + "="*50)

    # 3. Achievements
    print("\n3. EXTRACTED ACHIEVEMENTS:")
    for bullet in resume_bullets:
        achievements = extract_achievements(bullet)
        for ach in achievements:
            print(f"   {ach['action']} {ach['target']} by {ach['metric']}")
    print("\n" + "="*50)

    # 4. Experience Duration
    print("\n4. EXPERIENCE DURATION:")
    for bullet in resume_bullets:
        durations = extract_experience_duration(bullet)
        for dur in durations:
            print(f"   {dur['amount']}+ {dur['unit']}")
    print("\n" + "="*50)

    # 5. Full Analysis
    print("\n5. FULL ANALYSIS:")
    analysis = analyze_resume_bullets(resume_bullets)
    print(f"   Total Achievements: {len(analysis['achievements'])}")
    print(f"   Total Actions: {len(analysis['subject_verb_object'])}")
    print(f"   Total Durations: {len(analysis['durations'])}")
