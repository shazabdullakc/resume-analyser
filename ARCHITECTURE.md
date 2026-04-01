# Architecture & Design Guide

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     STREAMLIT WEB APP                           │
│  (streamlit_app.py) - Upload resume, paste JD, view results    │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ↓
┌─────────────────────────────────────────────────────────────────┐
│                      CORE MATCHER                               │
│  (core.py) - Combines all 7 modules into one analysis          │
└────┬───────┬───────────┬───────────┬────────────┬────────┬─────┘
     │       │           │           │            │        │
     ↓       ↓           ↓           ↓            ↓        ↓
   [1]     [2]         [3]         [4]          [5]      [6]    [7]
   TEXT  PREPROC      POS         NER          TFIDF   EMBED   DEPEND
```

---

## Data Flow Example

### Input: Resume & Job Description

```
Resume:
┌─────────────────────────────────────┐
│ Senior Python Developer at Google   │
│ 5 years with FastAPI & PostgreSQL   │
│ Led team of 4, reduced latency 40%  │
└─────────────────────────────────────┘

Job Description:
┌─────────────────────────────────────┐
│ Looking for Python Engineer          │
│ Must know: Python, FastAPI,          │
│ PostgreSQL, Docker, Kubernetes       │
└─────────────────────────────────────┘
```

### Processing Pipeline:

```
[1] EXTRACT TEXT
├─ Convert PDF/TXT → raw string
└─ Output: "Senior Python Developer at Google..."

[2] PREPROCESS
├─ Lowercase, remove URLs, clean text
├─ Tokenize (split into words)
└─ Output: ["senior", "python", "developer", "google", ...]

[3] POS TAG
├─ Label each word: NOUN, VERB, ADJ, etc.
├─ Extract verbs: ["led", "reduced"]
├─ Extract nouns: ["developer", "team", "latency"]
└─ Output: POS tags for each word

[4] NER (Named Entity Recognition)
├─ Find: PERSON (name), ORG (Google), DATE (5 years)
├─ Extract structured facts
└─ Output: {name: "...", companies: ["Google"], years: 5}

[5] TF-IDF
├─ Score keyword importance
├─ Find: Resume has [Python, FastAPI, PostgreSQL]
├─ Missing: [Docker, Kubernetes]
└─ Output: Keyword gaps + similarity scores

[6] EMBEDDINGS
├─ Convert text → 384-dimensional vectors
├─ Measure semantic similarity between texts
├─ Handle synonyms: "Developer" ≈ "Engineer"
└─ Output: 0.85 (85% semantic match)

[7] DEPENDENCY PARSING
├─ Extract relationships: who did what
├─ "Led team of 4" → {action: led, object: team, size: 4}
├─ "Reduced latency 40%" → {action: reduced, metric: 40%}
└─ Output: Structured achievements

[CORE] COMBINE ALL
├─ TF-IDF similarity: 60%
├─ Semantic similarity: 85%
├─ Skill coverage: 60%
├─ Final = 0.35*60% + 0.40*85% + 0.25*60% = 70%
└─ Output: 70% Match Score ✅
```

---

## Module Relationships

### Module Dependencies:

```
streamlit_app.py
    │
    ├─ core.py (main processor)
    │   ├─ 1_text_extraction.py
    │   ├─ 2_preprocessing.py
    │   ├─ 3_pos_tagging.py
    │   ├─ 4_ner_extraction.py
    │   ├─ 5_tfidf_keywords.py
    │   ├─ 6_word_embeddings.py
    │   └─ 7_dependency_parsing.py
    │
    └─ Direct calls to extract_text()
```

### Data Types Flow:

```
str (raw text)
    ↓
[1] Text Extraction
    ↓
str (extracted text)
    ↓
[2] Preprocessing
    ↓
str (cleaned) + List[str] (tokens)
    ↓
[3] POS Tag
    ↓
List[Tuple[str, str]] (word, pos)
    ↓
[4] NER
    ↓
Dict[str, List[str]] (entities by type)
    ↓
[5] TF-IDF
    ↓
float (similarity), List[str] (keywords)
    ↓
[6] Embeddings
    ↓
np.ndarray (vectors), float (similarity)
    ↓
[7] Dependency Parsing
    ↓
List[Dict] (extracted facts)
    ↓
[CORE] Final Result
    ↓
Dict (complete analysis with score)
```

---

## Score Calculation Logic

### Level 1: Component Scores

```python
# From Module 5 (TF-IDF)
keyword_score = similarity_between_vectors(resume_tfidf, jd_tfidf)
# Result: 0.65 (65%)

# From Module 6 (Embeddings)
semantic_score = cosine_similarity(resume_embedding, jd_embedding)
# Result: 0.82 (82%)

# From Module 5 (Coverage)
coverage_score = matching_keywords / total_jd_keywords
# Result: 0.60 (60%)
```

### Level 2: Weighted Average

```python
final_score = (
    0.35 * keyword_score +      # 35% weight: exact match
    0.40 * semantic_score +     # 40% weight: meaning match
    0.25 * coverage_score       # 25% weight: breadth match
)

# Calculation:
# = 0.35 * 0.65 + 0.40 * 0.82 + 0.25 * 0.60
# = 0.2275 + 0.328 + 0.15
# = 0.7055
# ≈ 70.55% ✅
```

### Level 3: Interpretation

```python
if score >= 0.85:
    recommendation = "🟢 Excellent match! Apply immediately."
elif score >= 0.70:
    recommendation = "🟡 Good match. Address skill gaps."
elif score >= 0.55:
    recommendation = "🟠 Moderate match. Gain skills first."
else:
    recommendation = "🔴 Low match. Significant work needed."
```

---

## Key Design Decisions

### 1. **Modular Architecture**
- **Why:** Each NLP technique isolated
- **Benefit:** Easy to understand, test, modify, debug
- **Alternative:** Monolithic (harder to learn)

### 2. **Weighted Scoring**
- **Why:** Different signals have different importance
- **Weights:** 35% keyword + 40% semantic + 25% coverage
- **Adjustable:** Weights can change by domain

### 3. **Pre-trained Models**
- **Why:** Faster, better quality than training from scratch
- **Trade-off:** Less customization vs. simplicity
- **Alternative:** Fine-tune on company data (for production)

### 4. **Sentence Transformers over Word2Vec**
- **Why:** Works at sentence level, not just words
- **Benefit:** Better semantic similarity
- **Cost:** Slightly slower but worth it

### 5. **Streamlit for Frontend**
- **Why:** Zero frontend knowledge needed
- **Benefit:** Rapid prototyping for college project
- **Alternative:** React+FastAPI for production

---

## Scaling Strategy

### Current (College Project)

```
Single Process
↓
All-in-memory
↓
Streamlit App
↓
Local deployment
```

### Stage 1: API Wrapper

```python
# api.py - FastAPI wrapper around core.py
from fastapi import FastAPI
from core import match_resume_to_jd

app = FastAPI()

@app.post("/analyze")
def analyze(resume: str, jd: str):
    result = match_resume_to_jd(resume, jd)
    return result
```

### Stage 2: Caching

```python
# Add Redis for embedding cache
from redis import Redis

redis = Redis()

def get_embedding(text):
    cached = redis.get(f"embed:{hash(text)}")
    if cached:
        return cached
    embedding = model.encode(text)
    redis.set(f"embed:{hash(text)}", embedding)
    return embedding
```

### Stage 3: Async Workers

```python
# Celery for background jobs
from celery import Celery

app = Celery('resume_analyzer')

@app.task
def analyze_async(resume_id, jd_id):
    result = match_resume_to_jd(
        fetch_resume(resume_id),
        fetch_jd(jd_id)
    )
    save_result(resume_id, result)
```

### Stage 4: Database

```python
# PostgreSQL for storing analyses
from sqlalchemy import create_engine

engine = create_engine('postgresql://...')

def save_analysis(candidate_id, jd_id, score, details):
    db.session.add(Analysis(
        candidate_id=candidate_id,
        jd_id=jd_id,
        match_score=score,
        details=details
    ))
    db.session.commit()
```

### Stage 5: Kubernetes

```yaml
# Deploy as containerized microservices
apiVersion: apps/v1
kind: Deployment
metadata:
  name: resume-analyzer
spec:
  replicas: 3
  template:
    containers:
    - name: api
      image: resume-analyzer:latest
      ports:
      - containerPort: 8000
```

---

## Performance Characteristics

### Module Timing (per document pair)

| Module | Time | Bottleneck |
|--------|------|-----------|
| [1] Text Extraction | 0.1s | PDF parsing |
| [2] Preprocessing | 0.01s | Regex |
| [3] POS Tagging | 0.2s | spaCy inference |
| [4] NER | 0.2s | spaCy inference |
| [5] TF-IDF | 0.05s | Vectorization |
| [6] Embeddings | 2.0s | Model inference ⚠️ |
| [7] Dependency | 0.2s | spaCy inference |
| **Total** | **~2.8s** | Embeddings |

### Optimization Opportunities

1. **Cache embeddings** (60% speedup)
2. **Use faster model** (30% speedup)
3. **Parallel processing** (2x speedup)
4. **Batch processing** (5x speedup for multiple)

---

## Extension Points

### Add New Scoring Dimension

```python
# In core.py
def calculate_industry_match(resume, jd):
    # Custom industry matching logic
    return score

final_score = (
    0.30 * keyword_score +
    0.35 * semantic_score +
    0.20 * coverage +
    0.15 * industry_match  # NEW
)
```

### Custom NER for Skills

```python
# skills_ner.py
TECH_SKILLS = {
    "python", "javascript", "java", "go",
    "aws", "gcp", "azure", "kubernetes", ...
}

def extract_tech_skills(text):
    return [word for word in text.split()
            if word.lower() in TECH_SKILLS]
```

### Fine-tune for Domain

```python
# Fine-tune embeddings on job posting data
from sentence_transformers import SentenceTransformer
from sentence_transformers import InputExample, losses

# Train on your data
model = SentenceTransformer('all-MiniLM-L6-v2')
train_examples = [InputExample(texts=[...], label=0.8), ...]
model.fit(train_objectives=[(model, losses.CosineSimilarityLoss())],
          epochs=1,
          warmup_steps=100)
```

---

## Testing Strategy

### Unit Tests (per module)

```python
# test_3_pos_tagging.py
def test_extract_verbs():
    text = "I developed a model"
    verbs = extract_verbs(text)
    assert "developed" in verbs
```

### Integration Tests (core.py)

```python
# test_core.py
def test_match_resume_to_jd():
    result = match_resume_to_jd(sample_resume, sample_jd)
    assert 0 <= result['match_score'] <= 1
    assert 'missing_skills' in result
```

### End-to-End Tests (web app)

```python
# test_streamlit.py
from streamlit.testing.v1 import AppTest

at = AppTest.from_file("streamlit_app.py")
at.run()
assert "Match Score" in at.text
```

---

## Common Customizations

### For Specific Industries

```python
# Tech companies value different things
TECH_WEIGHTS = {
    'keyword': 0.25,    # Less important
    'semantic': 0.50,   # Very important (culture fit)
    'coverage': 0.25,   # Skills less rigid
}

# Finance companies are strict
FINANCE_WEIGHTS = {
    'keyword': 0.50,    # Very strict matching
    'semantic': 0.25,   # Less important
    'coverage': 0.25,   # Must have all
}
```

### For Different Roles

```python
# Senior roles: care about achievements
SENIOR_WEIGHTS = {
    'tfidf': 0.30,
    'semantic': 0.35,
    'coverage': 0.20,
    'achievements': 0.15  # NEW
}

# Junior roles: care about skills
JUNIOR_WEIGHTS = {
    'tfidf': 0.40,
    'semantic': 0.35,
    'coverage': 0.25,
}
```

---

## Debugging & Monitoring

### Enable Debug Logging

```python
# In core.py
import logging

logging.basicConfig(level=logging.DEBUG)

def match_resume_to_jd(resume, jd, debug=False):
    if debug:
        print(f"Resume tokens: {len(get_tokens(resume))}")
        print(f"JD tokens: {len(get_tokens(jd))}")
        print(f"TF-IDF score: {keyword_score:.2f}")
    ...
```

### Monitor in Production

```python
# Track analysis quality
def save_analysis_metrics(result):
    metrics = {
        'timestamp': now(),
        'match_score': result['match_score'],
        'user_action': 'applied' or 'skipped',
        'feedback': user_feedback,
    }
    # Store in database for analysis
```

---

## Summary

This architecture is:
- **Modular:** Each NLP technique isolated
- **Scalable:** Can grow from Streamlit → API → distributed system
- **Educational:** Clear separation of concerns
- **Maintainable:** Easy to debug, modify, test
- **Cost-effective:** Open-source only

Perfect for a college project that demonstrates NLP mastery!
