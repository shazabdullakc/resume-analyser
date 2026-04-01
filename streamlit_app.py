"""
STREAMLIT FRONTEND
==================
Web UI for the resume analyzer
Run with: streamlit run streamlit_app.py
"""

import streamlit as st
import sys
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from 1_text_extraction import extract_text
from 2_preprocessing import preprocess_text
from core import match_resume_to_jd

# Page config
st.set_page_config(
    page_title="Smart Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.metric {
    background: linear-gradient(to right, #667eea 0%, #764ba2 100%);
    color: white;
    padding: 20px;
    border-radius: 10px;
    margin: 10px 0;
}
.match-high {
    color: #00a86b;
    font-weight: bold;
}
.match-medium {
    color: #ffa500;
    font-weight: bold;
}
.match-low {
    color: #ff4444;
    font-weight: bold;
}
</style>
""", unsafe_allow_html=True)

# Header
st.title("📄 Smart Resume Analyzer & Job Matcher")
st.write("Powered by NLP techniques: TF-IDF, POS Tagging, NER, Embeddings & Dependency Parsing")

# Sidebar - Instructions
with st.sidebar:
    st.header("📖 How It Works")
    st.markdown("""
    This tool uses 7 NLP techniques to match your resume with job descriptions:

    1. **Text Extraction** - Reads PDF/text files
    2. **Preprocessing** - Cleans and normalizes text
    3. **POS Tagging** - Identifies skills and actions
    4. **NER** - Extracts names, companies, dates
    5. **TF-IDF** - Finds important keywords
    6. **Embeddings** - Understands semantic meaning
    7. **Dependency Parsing** - Extracts achievements

    **Score Interpretation:**
    - 🟢 85%+ : Excellent match
    - 🟡 70-84% : Good match
    - 🟠 55-69% : Moderate match
    - 🔴 <55% : Low match
    """)

    st.markdown("---")
    st.subheader("Sample Data")
    if st.checkbox("Load Sample Resume & JD"):
        st.session_state.sample_mode = True
    else:
        st.session_state.sample_mode = False

# Main content
col1, col2 = st.columns(2)

with col1:
    st.subheader("📥 Upload Resume")
    resume_file = st.file_uploader("Upload Resume (PDF or TXT)", type=["pdf", "txt"], key="resume")

    if resume_file is not None:
        try:
            resume_text = extract_text(resume_file)
            st.success("✅ Resume uploaded successfully")
            with st.expander("View extracted text"):
                st.text_area("Resume Text", resume_text, height=200, disabled=True)
        except Exception as e:
            st.error(f"❌ Error reading resume: {str(e)}")
            resume_text = None
    elif st.session_state.get("sample_mode"):
        resume_text = """
        John Doe
        john.doe@email.com | LinkedIn.com/in/johndoe | (555) 123-4567

        PROFESSIONAL SUMMARY
        Senior Software Engineer with 5 years of experience in Python and cloud technologies.
        Proven track record of building scalable applications and leading technical teams.

        EXPERIENCE
        Senior Software Engineer | Google (2021 - Present)
        - Developed microservices using Python and FastAPI
        - Managed a team of 4 engineers
        - Reduced latency by 40% through optimization
        - Deployed applications on AWS (EC2, S3, Lambda)

        Software Engineer | Stripe (2019 - 2021)
        - Built payment processing pipelines using Python
        - Implemented REST APIs with FastAPI
        - Deployed applications using Docker and Kubernetes
        - Worked with PostgreSQL databases

        SKILLS
        Languages: Python, JavaScript, SQL
        Frameworks: FastAPI, Django, Flask
        Cloud: AWS (EC2, S3, Lambda), Docker, Kubernetes
        Databases: PostgreSQL, MongoDB
        Tools: Git, GitHub, Jira

        EDUCATION
        B.S. Computer Science | Stanford University (2019)
        """
        st.info("📌 Using sample resume")
    else:
        resume_text = None

with col2:
    st.subheader("📝 Job Description")
    jd_text = st.text_area("Paste Job Description here", height=300, key="jd")

    if st.session_state.get("sample_mode") and not jd_text:
        jd_text = """
        Senior Backend Engineer - Google
        Location: San Francisco, California

        About the Role:
        We are looking for an experienced Senior Backend Engineer to join our team.

        Required Qualifications:
        - 5+ years of software development experience
        - Expert-level Python programming skills
        - Strong knowledge of FastAPI or similar web frameworks
        - Experience with PostgreSQL and relational databases
        - Proven experience with AWS services (EC2, S3, Lambda)
        - Proficiency with Docker and container orchestration (Kubernetes)
        - Experience designing and building REST APIs
        - Strong knowledge of system design and scalability

        Responsibilities:
        - Design and develop scalable microservices
        - Lead technical initiatives and mentor junior engineers
        - Build and maintain CI/CD pipelines
        - Collaborate with cross-functional teams
        - Optimize system performance and reliability

        Nice to Have:
        - Experience with NoSQL databases (MongoDB)
        - Kubernetes production experience
        - Open source contributions
        """
        st.info("📌 Using sample job description")

# Analysis Button
if st.button("🔍 Analyze Match", use_container_width=True, type="primary"):
    if resume_text and jd_text:
        with st.spinner("Analyzing resume and job description..."):
            try:
                result = match_resume_to_jd(resume_text, jd_text)

                # Display overall score
                score = result['match_score']
                if score >= 0.85:
                    score_color = "🟢"
                    score_class = "match-high"
                elif score >= 0.70:
                    score_color = "🟡"
                    score_class = "match-medium"
                elif score >= 0.55:
                    score_color = "🟠"
                    score_class = "match-medium"
                else:
                    score_color = "🔴"
                    score_class = "match-low"

                st.markdown(f"---")
                st.markdown(f"### {score_color} Overall Match Score: **{score:.1%}**")
                st.markdown(result['gaps']['recommendation'])

                # Score Breakdown
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Keyword Match", f"{result['score_breakdown']['keyword_match']:.1%}")
                with col2:
                    st.metric("Semantic Match", f"{result['score_breakdown']['semantic_match']:.1%}")
                with col3:
                    st.metric("Skill Coverage", f"{result['score_breakdown']['skill_coverage']:.1%}")

                st.markdown("---")

                # Tabs for detailed analysis
                tab1, tab2, tab3, tab4, tab5 = st.tabs([
                    "📊 Skills Analysis",
                    "👤 Candidate Profile",
                    "💼 Job Requirements",
                    "📈 Detailed Scores",
                    "ℹ️ How it Works"
                ])

                with tab1:
                    st.subheader("Skill Matching")

                    col1, col2 = st.columns(2)
                    with col1:
                        st.write(f"✅ **Matching Skills ({len(result['matching_skills'])})**")
                        for skill in result['matching_skills'][:10]:
                            st.write(f"  • {skill}")

                    with col2:
                        st.write(f"❌ **Missing Skills ({len(result['missing_skills'])})**")
                        for skill in result['missing_skills'][:10]:
                            st.write(f"  • {skill}")

                    if result['semantic_skill_matches']:
                        st.write("**Semantic Matches (synonyms/related skills)**")
                        for resume_skill, jd_skill, sim in result['semantic_skill_matches'][:5]:
                            st.write(f"  • {resume_skill} ≈ {jd_skill} ({sim:.1%})")

                with tab2:
                    st.write("**Candidate Information**")
                    profile = result['candidate_profile']
                    st.write(f"**Name:** {profile['name']}")
                    st.write(f"**Companies:** {', '.join(profile['companies']) if profile['companies'] else 'Not found'}")
                    st.write(f"**Locations:** {', '.join(profile['locations']) if profile['locations'] else 'Not found'}")

                    st.write("**Skills Identified**")
                    for skill in profile['skills'][:10]:
                        st.write(f"  • {skill}")

                    st.write("**Top Actions/Achievements**")
                    for action in profile['top_actions'][:10]:
                        st.write(f"  • {action}")

                with tab3:
                    st.write("**Job Requirements**")
                    job_req = result['job_requirements']
                    st.write(f"**Company:** {job_req['company']}")
                    st.write(f"**Locations:** {', '.join(job_req['locations']) if job_req['locations'] else 'Not specified'}")

                    st.write("**Required Skills**")
                    for skill in job_req['required_skills'][:10]:
                        st.write(f"  • {skill}")

                    st.write("**Required Actions**")
                    for action in job_req['required_actions'][:10]:
                        st.write(f"  • {action}")

                with tab4:
                    st.write("**Detailed Score Analysis**")
                    st.json({
                        'Overall Score': f"{score:.1%}",
                        'Keyword Match': f"{result['score_breakdown']['keyword_match']:.1%}",
                        'Semantic Match': f"{result['score_breakdown']['semantic_match']:.1%}",
                        'Skill Coverage': f"{result['score_breakdown']['skill_coverage']:.1%}",
                    })

                    st.write("**Top Keywords**")
                    col1, col2 = st.columns(2)
                    with col1:
                        st.write("From Resume:")
                        for word, score in result['score_breakdown'].get('top_resume_keywords', [])[:5]:
                            st.write(f"  • {word}: {score:.3f}")

                    with col2:
                        st.write("From Job Description:")
                        for word, score in result['score_breakdown'].get('top_jd_keywords', [])[:5]:
                            st.write(f"  • {word}: {score:.3f}")

                with tab5:
                    st.markdown("""
                    This analyzer uses 7 NLP techniques:

                    1. **Text Extraction** - Reads PDF/TXT files
                    2. **Preprocessing** - Cleans text, removes noise
                    3. **POS Tagging** - Identifies nouns (skills) and verbs (actions)
                    4. **NER** - Extracts people, companies, dates
                    5. **TF-IDF** - Finds important/unique keywords
                    6. **Word Embeddings** - Understands semantic meaning (developer ≈ engineer)
                    7. **Dependency Parsing** - Extracts achievement facts

                    **Final Score Formula:**
                    - 35% Keyword overlap (TF-IDF)
                    - 40% Semantic similarity (Embeddings)
                    - 25% Skill coverage (Unique skills in JD)
                    """)

                st.markdown("---")
                st.success("✅ Analysis complete!")

            except Exception as e:
                st.error(f"❌ Error during analysis: {str(e)}")
                st.write("Make sure both fields are filled and try again.")
    else:
        st.warning("⚠️ Please fill in both Resume and Job Description")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <small>
        Built with Python, spaCy, scikit-learn, sentence-transformers, and Streamlit
        <br>
        Educational project for learning NLP techniques
    </small>
</div>
""", unsafe_allow_html=True)
