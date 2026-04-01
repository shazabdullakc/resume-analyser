# Smart Resume Analyzer & Job Description Matcher

A comprehensive college project demonstrating **7 NLP techniques** to match resumes with job descriptions.

## 🎯 Project Goals

✅ Learn and implement all key NLP concepts
✅ Build a scalable, modular architecture
✅ Simple, understandable code (not over-engineered)
✅ **Zero cost** (open-source only)
✅ Educational value (understand *why* each technique)

---

## 🏗️ Architecture Overview

```
Resume/JD Input
    ↓
[1] Text Extraction (PDF/TXT)
    ↓
[2] Preprocessing (clean, tokenize)
    ↓
[3] POS Tagging (identify verbs/nouns)
    ↓
[4] NER (extract entities)
    ↓
[5] TF-IDF (keyword importance)
    ↓
[6] Embeddings (semantic similarity)
    ↓
[7] Dependency Parsing (extract facts)
    ↓
[CORE] Combine all → Match Score
    ↓
[STREAMLIT] Web UI → Results
```

---

## 🚀 Quick Start

### Installation

```bash
# Clone/navigate to project
cd resume-analyser

# Install dependencies
pip install -r requirements.txt

# Download spaCy model (required)
python -m spacy download en_core_web_sm
```

### Run the Web App

```bash
streamlit run streamlit_app.py
```

Then open: **http://localhost:8501**

### Run Individual Modules (for learning)

```bash
# Module 1: Text Extraction
python 1_text_extraction.py

# Module 2: Preprocessing
python 2_preprocessing.py

# Module 3: POS Tagging
python 3_pos_tagging.py

# Module 4: NER
python 4_ner_extraction.py

# Module 5: TF-IDF
python 5_tfidf_keywords.py

# Module 6: Embeddings
python 6_word_embeddings.py

# Module 7: Dependency Parsing
python 7_dependency_parsing.py

# Core Matcher
python core.py
```

---

## 📚 What Each Module Does

### Module 1: Text Extraction (`1_text_extraction.py`)

**Concept:** Extract raw text from files

**Why:** NLP needs text as input. PDFs are binary, so we need to convert them.

**Techniques:**
- `pdfplumber` — reads PDF pages
- Handles both PDF and TXT files
- Returns clean text string

**Example:**
```python
text = extract_text("resume.pdf")
# Output: "John Doe\nSoftware Engineer at Google..."
```

---

### Module 2: Preprocessing (`2_preprocessing.py`)

**Concept:** Clean and standardize text for NLP

**Why:** NLP algorithms work better on clean, consistent input
- Remove noise (URLs, emails, special chars)
- Lowercase (so "Python" and "python" are treated the same)
- Tokenize (split into words)

**Techniques:**
- Regex patterns for cleaning
- NLTK tokenization
- Remove stopwords (optional)

**Example:**
```python
raw = "Check out john.doe@email.com!!! Visit http://example.com"
clean = preprocess_text(raw)
# Output: "check out visit example com"
```

---

### Module 3: POS Tagging (`3_pos_tagging.py`)

**Concept:** Label each word's grammatical role

**Why:** Different parts-of-speech tell different stories:
- **Verbs** = What you DID (achievements)
- **Nouns** = What you DID it WITH (skills)
- **Adjectives** = HOW you did it

**Techniques:**
- spaCy's pre-trained POS tagger
- Identifies: NOUN, VERB, ADJ, PRON, DET, ADP, etc.

**Example:**
```python
text = "I developed a machine learning model"
pos_tags = pos_tag_text(text)
# Output: [("I", "PRON"), ("developed", "VERB"),
#          ("a", "DET"), ("machine", "NOUN"),
#          ("learning", "NOUN"), ("model", "NOUN")]

extract_verbs(text)  # → ["developed"]
extract_nouns(text)  # → ["machine", "learning", "model"]
```

---

### Module 4: Named Entity Recognition (NER) (`4_ner_extraction.py`)

**Concept:** Extract structured information (people, companies, dates, locations)

**Why:** Converts unstructured resume text into structured data

**Entities Recognized:**
- `PERSON` — names
- `ORG` — company names
- `GPE` — locations
- `DATE` — dates/durations
- `PRODUCT` — product names

**Example:**
```python
text = "John Doe worked at Google in San Francisco from 2021 to 2024"
entities = extract_entities(text)
# Output: [("John Doe", "PERSON"), ("Google", "ORG"),
#          ("San Francisco", "GPE"), ("2021 to 2024", "DATE")]
```

---

### Module 5: TF-IDF Keyword Matching (`5_tfidf_keywords.py`)

**Concept:** Find important keywords and gaps

**Why:** Some keywords are more important than others
- "Python" in job description = important skill
- "the" = noise (appears everywhere)
- TF-IDF assigns importance scores

**Formula:**
```
TF-IDF = Term Frequency × Inverse Document Frequency

TF = How often word appears in THIS doc
IDF = How rare is word across ALL docs

Result: Important unique words get high scores
```

**Example:**
```python
resume = "Python FastAPI PostgreSQL"
jd = "Python FastAPI PostgreSQL Docker Kubernetes"

similarity = find_tfidf_similarity(resume, jd)
# Output: 0.75 (75% keyword match)

gaps = find_missing_keywords(resume, jd)
# Output: ["Docker", "Kubernetes"] (missing from resume)
```

---

### Module 6: Word Embeddings (`6_word_embeddings.py`)

**Concept:** Convert words to vectors; measure semantic similarity

**Why:** Handles synonyms and meaning relationships
- "developer" ≈ "engineer" (similar meaning)
- "developer" ≠ "banana" (different meaning)
- TF-IDF only matches exact words

**Techniques:**
- Sentence-Transformers (recommended)
- Pre-trained on millions of text pairs
- 384-dimensional vectors per sentence

**How it Works:**
```
"software engineer" → [0.2, -0.5, 0.8, ..., 0.1] (384 numbers)
"software developer" → [0.21, -0.48, 0.82, ..., 0.12] (similar!)

Cosine Similarity = angle between vectors
= 0.95 (very similar)
```

**Example:**
```python
sim1 = semantic_similarity("developer", "engineer")
# Output: 0.85 (high similarity)

sim2 = semantic_similarity("developer", "banana")
# Output: 0.05 (low similarity)

# Handle synonyms in skills
skills_match = analyze_skill_match(
    ["Python Developer"],
    ["Python Engineer"]
)
# Output: Match found (0.92 similarity)
```

---

### Module 7: Dependency Parsing (`7_dependency_parsing.py`)

**Concept:** Extract grammatical relationships (who did what, how much, for how long)

**Why:** Turns unstructured bullet points into structured facts

**Key Dependencies:**
- `nsubj` — nominal subject (who)
- `obj` — object (what)
- `nmod` — noun modifier (how/when/where)
- `nummod` — numeric modifier (quantities)

**Example:**
```python
text = "Managed a team of 10 engineers for 3 years"

# Parsed relationships:
# Managed (ROOT)
#   ├─ team (obj)
#   │  └─ 10 (nummod) → engineers
#   └─ 3 years (nmod:tmod)

# Extracted facts:
{
    'action': 'Managed',
    'object': 'team',
    'size': '10',
    'scope': 'engineers',
    'duration': '3 years'
}
```

---

### Core Matcher (`core.py`)

**Combines all 7 modules into final score**

**Final Score Formula:**
```
Score = 0.35 × TF-IDF + 0.40 × Semantic + 0.25 × Coverage

35% - Keyword overlap (TF-IDF)
40% - Semantic understanding (Embeddings)
25% - Skill coverage (what % of JD keywords you have)
```

**Score Interpretation:**
- 🟢 **85%+** — Excellent match, apply immediately
- 🟡 **70-84%** — Good match, address gaps
- 🟠 **55-69%** — Moderate, foundational match
- 🔴 **<55%** — Low match, needs work

---

### Streamlit App (`streamlit_app.py`)

**Web interface for the matcher**

**Features:**
- Upload resume (PDF/TXT)
- Paste job description
- Get detailed analysis with:
  - Overall match score
  - Skill matching
  - Missing skills
  - Candidate profile
  - Job requirements
  - Score breakdown

---

## 📊 How Scores Work

### Example Walkthrough

**Resume Snippet:**
```
Senior Python Developer with 5 years at Google
Expertise: Python, FastAPI, PostgreSQL
```

**Job Description:**
```
Python Engineer needed
Requirements: Python, FastAPI, PostgreSQL, Docker, Kubernetes
```

### Score Calculation:

**1. TF-IDF Keyword Match:**
- Resume keywords: {Python, FastAPI, PostgreSQL}
- JD keywords: {Python, FastAPI, PostgreSQL, Docker, Kubernetes}
- Match: 3/5 = 60%
- TF-IDF score: **0.60**

**2. Semantic Similarity:**
- "Python Developer" ≈ "Python Engineer" → 0.95
- "FastAPI expertise" ≈ "FastAPI requirement" → 0.90
- Average semantic match: **0.85**

**3. Skill Coverage:**
- Matching: 3 skills
- Total unique: 5 skills
- Coverage: 3/5 = **0.60**

**4. Final Score:**
```
= 0.35 × 0.60 + 0.40 × 0.85 + 0.25 × 0.60
= 0.21 + 0.34 + 0.15
= 0.70
= 70% ✅ Good Match
```

---

## 🔧 Customization & Extension

### Adjust Scoring Weights

In `core.py`, change:
```python
final_score = (
    0.35 * keyword_score +      # Increase for keyword-heavy positions
    0.40 * semantic_score +     # Increase for role fit importance
    0.25 * coverage             # Increase for comprehensive skill needs
)
```

### Add Custom NER for Skills

Create a file `custom_ner.py` to recognize tech skills:
```python
# Train on skill dataset or use rule-based approach
TECH_SKILLS = {"Python", "AWS", "Docker", ...}
def extract_tech_skills(text):
    # Custom logic
```

### Use Different Embeddings Model

In `6_word_embeddings.py`:
```python
# Slower but more accurate
model = SentenceTransformer('all-mpnet-base-v2')

# Faster but less accurate
model = SentenceTransformer('all-MiniLM-L6-v2')  # Current
```

---

## 📦 Requirements Explained

```
pdfplumber==0.10.3          # Extract text from PDFs
spacy==3.7.2                # POS tagging, NER, dependency parsing
scikit-learn==1.3.2         # TF-IDF vectorizer
sentence-transformers==2.2.2 # Word embeddings (semantic similarity)
streamlit==1.28.1           # Web UI
numpy, pandas, nltk         # Supporting libraries
```

---

## 🧪 Testing

Each module has test examples at the bottom. Run individual modules:

```bash
python 5_tfidf_keywords.py
# Output shows TF-IDF analysis on sample data
```

---

## 📈 Scalability Notes

### For Production:

1. **Caching** — Cache embeddings for frequently analyzed documents
2. **Database** — Store analysis results in PostgreSQL
3. **API** — Wrap core.py in FastAPI for microservice
4. **Workers** — Use Celery for async processing
5. **Model Updates** — Periodically update spaCy/embeddings models

### Example Scaling Path:
```
Streamlit (current)
  → FastAPI backend
  → PostgreSQL for storing analyses
  → Redis cache for embeddings
  → Kubernetes for scaling
```

---

## 📝 Learning Path

**Week 1:** Modules 1-2 (text extraction, preprocessing)
**Week 2:** Modules 3-4 (POS tagging, NER)
**Week 3:** Modules 5-6 (TF-IDF, embeddings)
**Week 4:** Module 7 + Integration + Streamlit

---

## 🎓 College Use

### For Presentations:

1. Show each module individually (demo the test examples)
2. Explain the 7 NLP techniques with examples
3. Live demo: upload resume, analyze match
4. Discuss: why this architecture, scalability options

### For Documentation:

- Each module has detailed docstrings
- Examples at bottom of each file
- This README explains the concepts

### For Grading:

- ✅ Demonstrates all 7 NLP techniques
- ✅ Scalable modular architecture
- ✅ Working web interface
- ✅ Educational code (clear explanations)
- ✅ Zero cost (open-source)

---

## 🚀 Deployment

### Streamlit Cloud (Free)

```bash
# Push to GitHub
git add .
git commit -m "Resume analyzer"
git push

# Go to streamlit.io/cloud
# Connect GitHub repo → Deploy!
```

### Local Development

```bash
streamlit run streamlit_app.py --logger.level=debug
```

---

## 📚 Further Reading

- [spaCy Documentation](https://spacy.io/)
- [Scikit-learn TF-IDF](https://scikit-learn.org/stable/modules/feature_extraction.html#tfidf-term-weighting)
- [Sentence-Transformers](https://www.sbert.net/)
- [Dependency Parsing Explained](https://spacy.io/usage/linguistic-features#dependency-parse)

---

## 📄 License

Educational project - feel free to modify and learn from it!

---

**Author:** College Student
**Purpose:** Learning NLP concepts
**Status:** ✅ Complete & Working
