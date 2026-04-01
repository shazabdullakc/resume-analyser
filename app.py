"""
RESUME ANALYZER WEB APP
=======================
Run: streamlit run app.py
"""

import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

import pdfplumber
from core import match_resume_to_jd


# ─────────────────────────────────────────────
# PAGE CONFIG
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="ResMatch",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
  /* Hide Streamlit chrome */
  #MainMenu, footer, header { visibility: hidden; }
  [data-testid="stToolbar"] { display: none; }
  [data-testid="stDecoration"] { display: none; }

  /* Page background */
  [data-testid="stAppViewContainer"] {
      background: #F7F8FC;
  }

  /* Full-width top banner */
  .banner {
      background: linear-gradient(135deg, #6C63FF 0%, #4f46e5 100%);
      color: white;
      padding: 48px 0 40px 0;
      text-align: center;
      margin: -4rem -4rem 2.5rem -4rem;
  }
  .banner h1 {
      font-size: 2.8rem;
      font-weight: 800;
      letter-spacing: -1px;
      margin: 0 0 6px 0;
  }
  .banner p {
      font-size: 1rem;
      opacity: 0.85;
      margin: 0;
      font-weight: 400;
  }

  /* Section label */
  .section-label {
      font-size: 0.75rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 1.5px;
      color: #6C63FF;
      margin-bottom: 6px;
  }

  /* Card */
  .card {
      background: white;
      border-radius: 14px;
      padding: 22px 22px 8px 22px;
      border: 1.5px solid #ebebf5;
      box-shadow: 0 2px 12px rgba(108, 99, 255, 0.06);
  }
  .card-title {
      font-size: 1rem;
      font-weight: 700;
      color: #1a1a2e;
      margin-bottom: 14px;
  }

  /* Score card */
  .score-card {
      background: linear-gradient(135deg, #6C63FF 0%, #4f46e5 100%);
      border-radius: 16px;
      padding: 36px 20px;
      text-align: center;
      color: white;
      margin: 8px 0;
  }
  .score-card .label {
      font-size: 0.85rem;
      font-weight: 600;
      opacity: 0.8;
      text-transform: uppercase;
      letter-spacing: 2px;
  }
  .score-card .number {
      font-size: 5rem;
      font-weight: 800;
      line-height: 1;
      margin: 10px 0 6px 0;
  }
  .score-card .message {
      font-size: 0.95rem;
      opacity: 0.9;
      background: rgba(255,255,255,0.12);
      border-radius: 8px;
      padding: 8px 16px;
      display: inline-block;
      margin-top: 10px;
  }

  /* Stat pill */
  .stat-row {
      display: flex;
      gap: 12px;
      margin: 16px 0;
  }
  .stat {
      flex: 1;
      background: white;
      border: 1.5px solid #ebebf5;
      border-radius: 12px;
      padding: 16px;
      text-align: center;
  }
  .stat .stat-val {
      font-size: 2rem;
      font-weight: 800;
      color: #1a1a2e;
  }
  .stat .stat-key {
      font-size: 0.78rem;
      color: #888;
      text-transform: uppercase;
      letter-spacing: 1px;
  }

  /* Skill tags */
  .tag {
      display: inline-block;
      padding: 5px 13px;
      border-radius: 20px;
      font-size: 0.82rem;
      font-weight: 600;
      margin: 3px 3px 3px 0;
  }
  .tag-green { background: #dcfce7; color: #16a34a; }
  .tag-red   { background: #fee2e2; color: #dc2626; }
  .tag-blue  { background: #e0e7ff; color: #4f46e5; }
  .tag-purple{ background: #f3e8ff; color: #7c3aed; }

  /* Buttons */
  [data-testid="stBaseButton-primary"] > button,
  .stButton > button {
      border-radius: 10px !important;
      font-weight: 600 !important;
      font-size: 0.95rem !important;
      padding: 10px 0 !important;
      transition: all 0.2s ease !important;
  }

  /* Text area */
  [data-testid="stTextArea"] textarea {
      border-radius: 10px !important;
      border: 1.5px solid #e5e7eb !important;
      font-size: 0.9rem !important;
      background: #fafafa !important;
  }
  [data-testid="stTextArea"] textarea:focus {
      border-color: #6C63FF !important;
      box-shadow: 0 0 0 3px rgba(108, 99, 255, 0.1) !important;
  }

  /* Tab styling */
  .stTabs [data-baseweb="tab"] {
      font-weight: 600;
      font-size: 0.9rem;
  }

  /* Footer */
  .ft {
      text-align: center;
      color: #aaa;
      font-size: 0.82rem;
      padding: 32px 0 16px 0;
  }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# BANNER
# ─────────────────────────────────────────────

st.markdown("""
<div class="banner">
  <h1>🎯 ResMatch</h1>
  <p>Paste your resume & job description — get an instant match score</p>
</div>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────
# STATE
# ─────────────────────────────────────────────

if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""
if "jd_text" not in st.session_state:
    st.session_state.jd_text = ""

SAMPLE_RESUME = """Senior Software Engineer — John Doe

SUMMARY
5 years building Python backends at Google & Stripe.
Expert in FastAPI, PostgreSQL, AWS, Docker, Kubernetes.

EXPERIENCE
Google (2021–2024)
- Developed FastAPI microservices, reduced latency by 40%
- Managed team of 4 engineers
- Deployed on AWS (EC2, S3, Lambda), automated CI/CD

Stripe (2019–2021)
- Built Python payment pipelines, optimized PostgreSQL
- Deployed via Docker and Kubernetes

SKILLS
Python, FastAPI, Django, JavaScript, SQL, PostgreSQL, MongoDB, Redis
AWS, GCP, Docker, Kubernetes, Terraform, Git, Linux, REST, GraphQL"""

SAMPLE_JD = """Senior Backend Engineer — Google

REQUIREMENTS
- 5+ years Python development (FastAPI preferred)
- Strong AWS cloud experience
- PostgreSQL & relational database design
- Docker containerization, Kubernetes orchestration
- REST API design & system design
- GraphQL, Redis experience a plus

RESPONSIBILITIES
- Build scalable microservices
- Lead technical initiatives, mentor junior engineers
- Maintain CI/CD pipelines"""




# ─────────────────────────────────────────────
# INPUTS
# ─────────────────────────────────────────────

st.markdown('<p class="section-label">Your Information</p>', unsafe_allow_html=True)

c1, c2 = st.columns(2, gap="large")

with c1:
    st.markdown('<div class="card"><p class="card-title">📄 Your Resume</p></div>', unsafe_allow_html=True)
    input_mode = st.radio("", ["Paste Text", "Upload PDF / TXT"], horizontal=True,
                          key="input_mode", label_visibility="collapsed")

    if input_mode == "Upload PDF / TXT":
        uploaded = st.file_uploader("", type=["pdf", "txt"], key="cv_upload",
                                    label_visibility="collapsed")
        if uploaded:
            try:
                if uploaded.name.endswith(".pdf"):
                    with pdfplumber.open(uploaded) as pdf:
                        resume_text = "\n".join(p.extract_text() or "" for p in pdf.pages)
                    st.success(f"✅ Loaded: {uploaded.name}")
                else:
                    resume_text = uploaded.read().decode("utf-8")
                    st.success(f"✅ Loaded: {uploaded.name}")
            except Exception as e:
                st.error(f"Error reading file: {e}")
                resume_text = st.session_state.resume_text
        else:
            resume_text = st.session_state.resume_text
    else:
        resume_text = st.text_area(
            "", placeholder="Paste resume text here…",
            height=220, key="resume_input_area",
            value=st.session_state.resume_text,
            label_visibility="collapsed"
        )

with c2:
    st.markdown('<div class="card"><p class="card-title">💼 Job Description</p></div>', unsafe_allow_html=True)
    jd_text = st.text_area(
        "", placeholder="Paste job description here…",
        height=240, key="jd_input_area",
        value=st.session_state.jd_text,
        label_visibility="collapsed"
    )

# ─────────────────────────────────────────────
# ACTIONS
# ─────────────────────────────────────────────

b1, b2, b3 = st.columns([3, 1.2, 1.2], gap="small")

with b1:
    analyze = st.button("Analyze Match →", use_container_width=True, type="primary")

with b2:
    if st.button("Load Sample", use_container_width=True):
        st.session_state.resume_text = SAMPLE_RESUME
        st.session_state.jd_text = SAMPLE_JD
        st.rerun()

with b3:
    if st.button("Clear", use_container_width=True):
        st.session_state.resume_text = ""
        st.session_state.jd_text = ""
        st.rerun()


# ─────────────────────────────────────────────
# RESULTS
# ─────────────────────────────────────────────

if analyze:
    if resume_text.strip() and jd_text.strip():
        with st.spinner("Running all 7 NLP modules… (first run loads models, ~15s)"):
            r = match_resume_to_jd(resume_text, jd_text)

        st.markdown("---")
        st.markdown('<p class="section-label">Results</p>', unsafe_allow_html=True)

        # Score + stats
        left, right = st.columns([1, 2], gap="large")

        with left:
            st.markdown(f"""
            <div class="score-card">
                <div class="label">Match Score</div>
                <div class="number">{r['match_score']:.0%}</div>
                <div class="message">{r['label']}</div>
                <div style="opacity:0.8;font-size:0.85rem;margin-top:8px">{r['message']}</div>
            </div>
            """, unsafe_allow_html=True)

        with right:
            matching  = r['matching_keywords']
            missing   = r['missing_keywords']
            coverage  = r['coverage'] * 100
            st.markdown(f"""
            <div class="stat-row">
                <div class="stat">
                    <div class="stat-val" style="color:#16a34a">{len(matching)}</div>
                    <div class="stat-key">Keywords Matched</div>
                </div>
                <div class="stat">
                    <div class="stat-val" style="color:#dc2626">{len(missing)}</div>
                    <div class="stat-key">Keywords Missing</div>
                </div>
                <div class="stat">
                    <div class="stat-val" style="color:#4f46e5">{coverage:.0f}%</div>
                    <div class="stat-key">Coverage</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            if missing:
                miss_tags = "".join(f'<span class="tag tag-red">{s}</span>' for s in missing[:6])
                st.markdown(f"**Top missing keywords**<br>{miss_tags}", unsafe_allow_html=True)
            else:
                st.success("🎉 You cover all required keywords!")

        st.markdown("---")

        tab1, tab2, tab3, tab4, tab5 = st.tabs([
            "Skills Gap", "Keywords", "Your Profile", "Score Breakdown", "Next Steps"
        ])

        with tab1:
            # Semantic matches (synonym-aware) from embeddings
            exact   = r['exact_skill_matches']
            semantic= r['semantic_skill_matches']
            unmatched = r['unmatched_skills']

            a, b = st.columns(2, gap="large")
            with a:
                st.markdown("**Matching Skills ✅**")
                tags = "".join(f'<span class="tag tag-green">{m}</span>' for m in matching[:12])
                st.markdown(tags or "<span style='color:#888'>None found</span>", unsafe_allow_html=True)

                if semantic:
                    st.markdown("**Semantic matches (synonyms) 🔀**")
                    for res, jd_s, score in semantic[:5]:
                        st.markdown(f'<span class="tag tag-blue">{res}</span> ≈ <span class="tag tag-purple">{jd_s}</span> `{score:.0%}`', unsafe_allow_html=True)

            with b:
                st.markdown("**Missing Skills ❌**")
                tags = "".join(f'<span class="tag tag-red">{s}</span>' for s in missing[:12])
                st.markdown(tags or "<span style='color:#16a34a'>Nothing missing!</span>", unsafe_allow_html=True)

                if unmatched:
                    st.markdown("**Unmatched required skills**")
                    st.markdown("".join(f'<span class="tag tag-red">{s}</span>' for s in unmatched[:8]), unsafe_allow_html=True)

        with tab2:
            a, b = st.columns(2, gap="large")
            with a:
                st.markdown("**Your resume keywords (TF-IDF)**")
                st.markdown("".join(
                    f'<span class="tag tag-blue">{k} <small style="opacity:0.6">{s:.2f}</small></span>'
                    for k, s in r['resume_top_keywords'][:10]
                ), unsafe_allow_html=True)
            with b:
                st.markdown("**Job description keywords (TF-IDF)**")
                st.markdown("".join(
                    f'<span class="tag tag-purple">{k} <small style="opacity:0.6">{s:.2f}</small></span>'
                    for k, s in r['jd_top_keywords'][:10]
                ), unsafe_allow_html=True)

        with tab3:
            a, b = st.columns(2, gap="large")
            with a:
                st.markdown("**Candidate (NER)**")
                st.markdown(f"- **Name:** {r['candidate_name']}")
                st.markdown(f"- **Companies:** {', '.join(r['candidate_companies']) or '—'}")
                st.markdown(f"- **Locations:** {', '.join(r['candidate_locations']) or '—'}")

                st.markdown("**Action Verbs (POS Tagging)**")
                verbs = list(set(r['action_verbs']))[:12]
                st.markdown("".join(f'<span class="tag tag-blue">{v}</span>' for v in verbs) or "None detected", unsafe_allow_html=True)

                if r['achievements']:
                    st.markdown("**Achievements (Dependency Parsing)**")
                    for ach in r['achievements'][:4]:
                        sentence = ach.get('full_sentence', '').strip()
                        if sentence:
                            st.caption(f"• {sentence[:100]}")

            with b:
                st.markdown("**Job (NER)**")
                st.markdown(f"- **Company:** {r['job_company']}")
                st.markdown(f"- **Locations:** {', '.join(r['job_locations']) or '—'}")

                st.markdown("**Required Skills (POS Noun Chunks)**")
                st.markdown("".join(
                    f'<span class="tag tag-purple">{s}</span>' for s in r['required_skills'][:12]
                ) or "None", unsafe_allow_html=True)

        with tab4:
            st.markdown("**How the score was calculated**")
            col1, col2, col3 = st.columns(3)
            col1.metric("TF-IDF (35%)",    f"{r['keyword_score']:.0%}")
            col2.metric("Semantic (40%)",  f"{r['semantic_score']:.0%}")
            col3.metric("Coverage (25%)",  f"{r['coverage']:.0%}")
            st.markdown(f"""
            ```
            Final = 0.35 × {r['keyword_score']:.2f}  +  0.40 × {r['semantic_score']:.2f}  +  0.25 × {r['coverage']:.2f}
                  = {r['match_score']:.2f}  →  {r['match_score']:.0%}
            ```
            - **TF-IDF** — keyword importance overlap
            - **Semantic** — meaning similarity via sentence embeddings
            - **Coverage** — % of JD keywords present in resume
            """)

        with tab5:
            if missing:
                st.markdown("#### Skills to build")
                st.markdown("".join(f'<span class="tag tag-red">{s}</span>' for s in missing), unsafe_allow_html=True)
                st.markdown("""
                **Action plan:**
                1. Pick the top 2–3 missing skills most relevant to the role
                2. Build a small project using each one
                3. Push to GitHub and add to your resume
                4. Apply — showing learning speed matters too
                """)
            else:
                st.success("You're a strong match. Apply and start interview prep!")

    else:
        st.warning("Fill in both fields to get your match score.")


st.markdown('<div class="ft">ResMatch · Built with Python & Streamlit · NLP Project 2026</div>', unsafe_allow_html=True)
