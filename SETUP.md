# Setup Guide

## Prerequisites

- Python 3.8+
- pip (package manager)

## Step 1: Install Dependencies

```bash
cd resume-analyser
pip install -r requirements.txt
```

This installs:
- `pdfplumber` — PDF extraction
- `spacy` — NLP (POS, NER, parsing)
- `scikit-learn` — TF-IDF
- `sentence-transformers` — Embeddings
- `streamlit` — Web UI
- Supporting: numpy, pandas, nltk

## Step 2: Download spaCy Model

```bash
python -m spacy download en_core_web_sm
```

This is required for POS tagging, NER, and dependency parsing.

## Step 3: Run the App

```bash
streamlit run streamlit_app.py
```

Open your browser to: `http://localhost:8501`

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'spacy'"
```bash
pip install spacy
python -m spacy download en_core_web_sm
```

### "Permission denied" (on Mac/Linux)
```bash
chmod +x *.py
```

### "Sentence-transformers not found"
```bash
pip install sentence-transformers
```
(This happens on first run, then auto-installs)

### Streamlit not found
```bash
pip install streamlit
```

### Port 8501 already in use
```bash
streamlit run streamlit_app.py --server.port 8502
```

---

## Test Individual Modules

Verify each module works:

```bash
# Test text extraction
python 1_text_extraction.py

# Test preprocessing
python 2_preprocessing.py

# Test POS tagging
python 3_pos_tagging.py

# Test NER
python 4_ner_extraction.py

# Test TF-IDF
python 5_tfidf_keywords.py

# Test embeddings
python 6_word_embeddings.py

# Test dependency parsing
python 7_dependency_parsing.py

# Test core matcher
python core.py
```

Each module outputs example results at the bottom.

---

## Performance Notes

**First Run:** Takes longer (downloads embedding models ~300MB)
**Subsequent Runs:** Fast (models cached locally)

On first run, you'll see:
```
Downloading models...
Caching models in ~/.cache/huggingface
```

This is normal and only happens once.

---

## Next Steps

1. **Understand the code** — Read each module's docstrings
2. **Run examples** — Execute individual modules to see NLP in action
3. **Try the web app** — Upload resumes and analyze matches
4. **Customize** — Adjust scoring weights, add features
5. **Deploy** — Push to Streamlit Cloud (free)

---

## File Structure

```
resume-analyser/
├── 1_text_extraction.py      # Extract PDF/TXT
├── 2_preprocessing.py        # Clean text
├── 3_pos_tagging.py          # Identify grammar
├── 4_ner_extraction.py       # Extract entities
├── 5_tfidf_keywords.py       # Find keywords
├── 6_word_embeddings.py      # Semantic matching
├── 7_dependency_parsing.py   # Extract facts
├── core.py                   # Combine all
├── streamlit_app.py          # Web UI
├── requirements.txt          # Dependencies
├── README.md                 # Full documentation
└── SETUP.md                  # This file
```

---

## Common Issues & Solutions

| Issue | Solution |
|-------|----------|
| "No module named X" | `pip install X` |
| Port already in use | `streamlit run streamlit_app.py --server.port 8502` |
| spaCy model missing | `python -m spacy download en_core_web_sm` |
| Slow first run | Normal (downloading embeddings), wait ~2-5 min |
| Memory error | Restart terminal, reduce file sizes |
| PDF not reading | Try TXT format first, or check PDF is text-based |

---

## Verify Installation

Run this quick check:

```python
python -c "
import pdfplumber
import spacy
from sklearn.feature_extraction.text import TfidfVectorizer
from sentence_transformers import SentenceTransformer
import streamlit
print('✅ All packages installed!')
print('Testing spacy...')
nlp = spacy.load('en_core_web_sm')
doc = nlp('Hello world')
print(f'✅ spaCy loaded: {[t.text for t in doc]}')
"
```

Should output:
```
✅ All packages installed!
Testing spacy...
✅ spaCy loaded: ['Hello', 'world']
```

---

**Ready to go!** Run `streamlit run streamlit_app.py` and start analyzing resumes.
