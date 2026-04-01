"""
MINIMAL DEMO: Resume Analyzer (No Heavy Dependencies)
=====================================================
Demonstrates the core concept without spaCy, scikit-learn compilation issues

Run this to see the concept in action:
  python demo.py
"""

from collections import Counter
import re
from typing import Dict, List, Set


class SimpleResumeAnalyzer:
    """Minimal resume analyzer using only Python stdlib + basic text processing"""

    def __init__(self):
        # Common stop words
        self.stopwords = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were', 'be', 'been',
            'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
            'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these',
            'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they', 'what', 'which'
        }

        # Common action verbs in tech
        self.action_verbs = {
            'developed', 'built', 'created', 'designed', 'implemented',
            'managed', 'led', 'optimized', 'improved', 'deployed',
            'architected', 'engineered', 'automated', 'integrated',
            'reduced', 'increased', 'accelerated', 'enhanced'
        }

    def clean_text(self, text: str) -> str:
        """Clean and normalize text"""
        # Remove URLs and emails
        text = re.sub(r'http\S+|www\S+|[\w\.-]+@[\w\.-]+\.\w+', '', text)
        # Convert to lowercase
        text = text.lower()
        # Remove special chars but keep hyphens (for multi-word skills)
        text = re.sub(r'[^a-z0-9\s\-]', '', text)
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text

    def tokenize(self, text: str) -> List[str]:
        """Split into words"""
        return text.split()

    def extract_keywords(self, text: str, top_n: int = 15) -> List[str]:
        """Extract important keywords (not stopwords)"""
        cleaned = self.clean_text(text)
        tokens = self.tokenize(cleaned)

        # Filter: remove stopwords and single chars
        keywords = [
            t for t in tokens
            if t not in self.stopwords and len(t) > 2
        ]

        # Count frequency
        freq = Counter(keywords)
        return [word for word, _ in freq.most_common(top_n)]

    def extract_verbs(self, text: str) -> List[str]:
        """Extract action verbs"""
        cleaned = self.clean_text(text)
        tokens = self.tokenize(cleaned)
        return [t for t in tokens if t in self.action_verbs]

    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """Extract entities (simple pattern matching)"""
        entities = {
            'companies': [],
            'locations': [],
            'skills': [],
            'years': []
        }

        # Find years (2020-2024, etc.)
        years = re.findall(r'20\d{2}', text)
        entities['years'] = list(set(years))

        # Find common tech skills
        tech_skills = {
            'python', 'javascript', 'java', 'go', 'rust', 'cpp', 'c#',
            'react', 'angular', 'vue', 'node', 'django', 'fastapi', 'flask',
            'aws', 'gcp', 'azure', 'kubernetes', 'docker', 'postgres',
            'mysql', 'mongodb', 'redis', 'elasticsearch',
            'git', 'linux', 'sql', 'rest', 'graphql', 'api'
        }
        cleaned = self.clean_text(text)
        found_skills = [skill for skill in tech_skills if skill in cleaned]
        entities['skills'] = list(set(found_skills))

        return entities

    def calculate_match_score(self, resume: str, jd: str) -> float:
        """
        Calculate match score based on keyword overlap

        Formula: matching_keywords / total_jd_keywords
        """
        resume_kw = set(self.extract_keywords(resume, top_n=50))
        jd_kw = set(self.extract_keywords(jd, top_n=50))

        if not jd_kw:
            return 0.0

        matching = len(resume_kw & jd_kw)
        total = len(jd_kw)

        return matching / total

    def analyze(self, resume: str, jd: str) -> Dict:
        """Complete analysis"""
        resume_keywords = self.extract_keywords(resume)
        jd_keywords = self.extract_keywords(jd)

        resume_skills = self.extract_entities(resume)
        jd_entities = self.extract_entities(jd)

        resume_verbs = self.extract_verbs(resume)

        # Calculate match
        score = self.calculate_match_score(resume, jd)

        # Find missing skills
        resume_skill_set = set(resume_skills['skills'])
        jd_skill_set = set(jd_entities['skills'])
        missing_skills = jd_skill_set - resume_skill_set
        matching_skills = resume_skill_set & jd_skill_set

        return {
            'match_score': score,
            'resume_keywords': resume_keywords,
            'jd_keywords': jd_keywords,
            'resume_skills': resume_skills['skills'],
            'required_skills': jd_entities['skills'],
            'missing_skills': list(missing_skills),
            'matching_skills': list(matching_skills),
            'resume_actions': resume_verbs,
            'recommendation': self._get_recommendation(score),
        }

    def _get_recommendation(self, score: float) -> str:
        """Get recommendation based on score"""
        if score >= 0.70:
            return "🟢 Excellent match! Apply immediately."
        elif score >= 0.50:
            return "🟡 Good match. Missing some skills."
        elif score >= 0.30:
            return "🟠 Moderate match. Address key gaps."
        else:
            return "🔴 Low match. Gain more skills first."


# Test
if __name__ == "__main__":
    analyzer = SimpleResumeAnalyzer()

    resume = """
    Senior Python Developer with 5 years at Google.
    Expert in Python, FastAPI, PostgreSQL, Docker.
    Led teams, optimized systems, improved performance.
    AWS certified, deployed on EC2 and Lambda.
    """

    jd = """
    We are looking for a Python Engineer.
    Required: Python, FastAPI, PostgreSQL, AWS.
    Must have Docker and Kubernetes experience.
    REST API design skills essential.
    """

    print("="*70)
    print("RESUME ANALYZER - MINIMAL DEMO")
    print("="*70)

    result = analyzer.analyze(resume, jd)

    print(f"\n📊 MATCH SCORE: {result['match_score']:.1%}")
    print(f"\n{result['recommendation']}")

    print(f"\n✅ MATCHING SKILLS: {', '.join(result['matching_skills'])}")
    print(f"❌ MISSING SKILLS: {', '.join(result['missing_skills']) if result['missing_skills'] else 'None!'}")

    print(f"\n📄 YOUR KEYWORDS: {', '.join(result['resume_keywords'][:8])}")
    print(f"📋 JD KEYWORDS: {', '.join(result['jd_keywords'][:8])}")

    print(f"\n💪 YOUR ACTION VERBS: {', '.join(result['resume_actions'])}")

    print("\n" + "="*70)
