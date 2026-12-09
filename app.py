import json
import os

import streamlit as st
from google import genai
from google.genai import types
from pypdf import PdfReader

# ---------------------------------------------------------------
# Page config
# ---------------------------------------------------------------
st.set_page_config(
    page_title="AI Resume Assistant",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------
# Custom CSS (dark neon / glassmorphism look)
# ---------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;600;800&display=swap');

    html, body, [class*="css"] { font-family: 'Poppins', sans-serif; }

    .stApp {
        background: radial-gradient(circle at 15% 10%, #1b1464 0%, #0b0b1f 45%, #05050f 100%);
        color: #e8e8ff;
    }

    section[data-testid="stSidebar"] {
        background: rgba(255, 255, 255, 0.04);
        backdrop-filter: blur(14px);
        border-right: 1px solid rgba(255, 255, 255, 0.08);
    }

    .hero {
        text-align: center;
        padding: 2.2rem 1rem 1.2rem 1rem;
    }
    .hero h1 {
        font-size: 3.1rem;
        font-weight: 800;
        background: linear-gradient(90deg, #00f5d4, #7b61ff, #ff4ecd);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
    }
    .hero p { color: #a9a9d6; font-size: 1.1rem; }

    .glass {
        background: rgba(255, 255, 255, 0.05);
        border: 1px solid rgba(255, 255, 255, 0.10);
        border-radius: 18px;
        padding: 1.3rem 1.5rem;
        backdrop-filter: blur(12px);
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35);
        margin-bottom: 1rem;
    }

    .score-ring {
        width: 150px; height: 150px; border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        margin: 0 auto 0.5rem auto;
        font-size: 2.4rem; font-weight: 800; color: #fff;
    }

    .chip {
        display: inline-block; padding: 0.25rem 0.8rem; margin: 0.2rem;
        border-radius: 999px; font-size: 0.85rem; font-weight: 600;
    }
    .chip-good { background: rgba(0, 245, 212, 0.15); color: #00f5d4; border: 1px solid #00f5d4; }
    .chip-bad  { background: rgba(255, 78, 205, 0.15); color: #ff4ecd; border: 1px solid #ff4ecd; }

    .stButton > button {
        width: 100%;
        background: linear-gradient(90deg, #7b61ff, #ff4ecd);
        color: white; border: none; border-radius: 12px;
        padding: 0.7rem 1rem; font-weight: 600; font-size: 1rem;
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(123, 97, 255, 0.55);
        color: white;
    }

    .stTabs [data-baseweb="tab-list"] { gap: 8px; }
    .stTabs [data-baseweb="tab"] {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 12px 12px 0 0; padding: 0.6rem 1.1rem;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #7b61ff55, #ff4ecd55) !important;
    }

    textarea, input { border-radius: 12px !important; }
    footer, #MainMenu { visibility: hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------
def get_api_key() -> str:
    """Priority: sidebar input -> Streamlit secrets -> environment variable."""
    key = st.session_state.get("sidebar_key", "").strip()
    if key:
        return key
    try:
        if "GOOGLE_API_KEY" in st.secrets:
            return st.secrets["GOOGLE_API_KEY"]
    except Exception:
        pass
    return os.environ.get("GOOGLE_API_KEY", "")


def extract_pdf_text(uploaded_file) -> str:
    reader = PdfReader(uploaded_file)
    return "\n".join((page.extract_text() or "") for page in reader.pages).strip()


def ask_gemini(prompt: str, model: str, as_json: bool = False, temperature: float = 0.7):
    client = genai.Client(api_key=get_api_key())
    config = types.GenerateContentConfig(
        temperature=temperature,
        response_mime_type="application/json" if as_json else "text/plain",
    )
    response = client.models.generate_content(model=model, contents=prompt, config=config)
    return response.text


def score_color(score: int) -> str:
    if score >= 80:
        return "conic-gradient(#00f5d4 {p}%, rgba(255,255,255,0.08) 0)"
    if score >= 60:
        return "conic-gradient(#ffd166 {p}%, rgba(255,255,255,0.08) 0)"
    return "conic-gradient(#ff4ecd {p}%, rgba(255,255,255,0.08) 0)"


# ---------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------
with st.sidebar:
    st.markdown("## ⚙️ Settings")
    st.text_input(
        "Google AI Studio API Key",
        type="password",
        key="sidebar_key",
        help="Get a free key at https://aistudio.google.com/apikey",
    )
    model_name = st.selectbox(
        "Gemini model",
        ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-2.0-flash"],
        index=0,
    )
    tone = st.select_slider(
        "Writing tone",
        options=["Professional", "Confident", "Creative", "Friendly"],
        value="Professional",
    )
    st.markdown("---")
    st.markdown(
        "**How to use**\n\n"
        "1. Add your API key\n"
        "2. Upload or paste your resume\n"
        "3. (Optional) Paste a job description\n"
        "4. Pick a tool and hit the button ✨"
    )
    if get_api_key():
        st.success("API key detected ✅")
    else:
        st.warning("No API key yet")

# ---------------------------------------------------------------
# Hero
# ---------------------------------------------------------------
st.markdown(
    """
    <div class="hero">
        <h1>🚀 AI Resume Assistant</h1>
        <p>Analyze, rewrite and tailor your resume with Google Gemini — in seconds.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------
# Inputs
# ---------------------------------------------------------------
col_a, col_b = st.columns(2, gap="large")

with col_a:
    st.markdown("### 📄 Your Resume")
    uploaded = st.file_uploader("Upload PDF", type=["pdf"], label_visibility="collapsed")
    resume_text = ""
    if uploaded:
        try:
            resume_text = extract_pdf_text(uploaded)
            st.success(f"Extracted {len(resume_text.split())} words from PDF")
        except Exception as e:
            st.error(f"Could not read PDF: {e}")
    resume_text = st.text_area(
        "Or paste your resume text",
        value=resume_text,
        height=260,
        placeholder="Paste your resume here...",
    )

with col_b:
    st.markdown("### 🎯 Target Job (optional)")
    job_desc = st.text_area(
        "Job description",
        height=330,
        placeholder="Paste the job description you are applying for...",
        label_visibility="collapsed",
    )

st.markdown("<br>", unsafe_allow_html=True)

# ---------------------------------------------------------------
# Tools
# ---------------------------------------------------------------
tab1, tab2, tab3, tab4 = st.tabs(
    ["📊 ATS Analysis", "✍️ Improve Resume", "💌 Cover Letter", "🎤 Interview Prep"]
)


def validate() -> bool:
    if not get_api_key():
        st.error("Please add your Google AI Studio API key in the sidebar.")
        return False
    if len(resume_text.strip()) < 50:
        st.error("Please upload or paste your resume first.")
        return False
    return True


# ---- Tab 1: ATS Analysis ----
with tab1:
    st.markdown("Get an ATS-style score, strengths, gaps and missing keywords.")
    if st.button("Analyze my resume", key="btn_analyze"):
        if validate():
            prompt = f"""
You are an expert recruiter and ATS specialist. Analyze the resume
{"against the job description" if job_desc.strip() else "for general quality"}.

Return ONLY valid JSON with this exact shape:
{{
  "score": <integer 0-100>,
  "summary": "<2-3 sentence overall verdict>",
  "strengths": ["..."],
  "weaknesses": ["..."],
  "matched_keywords": ["..."],
  "missing_keywords": ["..."],
  "suggestions": ["<specific actionable improvement>"]
}}

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_desc if job_desc.strip() else "Not provided"}
"""
            with st.spinner("Analyzing with Gemini..."):
                try:
                    raw = ask_gemini(prompt, model_name, as_json=True, temperature=0.3)
                    data = json.loads(raw)
                    score = max(0, min(100, int(data.get("score", 0))))

                    c1, c2 = st.columns([1, 2], gap="large")
                    with c1:
                        ring = score_color(score).format(p=score)
                        st.markdown(
                            f"""
                            <div class="glass" style="text-align:center">
                              <div class="score-ring" style="background:{ring};">
                                <div style="background:#0b0b1f;width:118px;height:118px;border-radius:50%;
                                            display:flex;align-items:center;justify-content:center;">
                                  {score}
                                </div>
                              </div>
                              <b>ATS Score</b>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                    with c2:
                        st.markdown(
                            f'<div class="glass"><b>Verdict</b><br>{data.get("summary","")}</div>',
                            unsafe_allow_html=True,
                        )

                    s1, s2 = st.columns(2, gap="large")
                    with s1:
                        st.markdown("#### 💪 Strengths")
                        for item in data.get("strengths", []):
                            st.markdown(f"- {item}")
                    with s2:
                        st.markdown("#### ⚠️ Weaknesses")
                        for item in data.get("weaknesses", []):
                            st.markdown(f"- {item}")

                    k1, k2 = st.columns(2, gap="large")
                    with k1:
                        st.markdown("#### ✅ Matched keywords")
                        st.markdown(
                            "".join(f'<span class="chip chip-good">{k}</span>' for k in data.get("matched_keywords", []))
                            or "_None found_",
                            unsafe_allow_html=True,
                        )
                    with k2:
                        st.markdown("#### ❌ Missing keywords")
                        st.markdown(
                            "".join(f'<span class="chip chip-bad">{k}</span>' for k in data.get("missing_keywords", []))
                            or "_None_",
                            unsafe_allow_html=True,
                        )

                    st.markdown("#### 🛠️ Suggestions")
                    for item in data.get("suggestions", []):
                        st.markdown(f"- {item}")
                except Exception as e:
                    st.error(f"Something went wrong: {e}")

# ---- Tab 2: Improve Resume ----
with tab2:
    st.markdown("Rewrite your resume with stronger action verbs and measurable impact.")
    if st.button("Improve my resume", key="btn_improve"):
        if validate():
            prompt = f"""
You are a professional resume writer. Rewrite the resume below in a {tone.lower()} tone.
Use strong action verbs, quantify achievements where plausible (do not invent employers
or degrees), keep it ATS-friendly, and use clear Markdown sections
(Summary, Skills, Experience, Projects, Education).
{"Tailor it to this job description:" + chr(10) + job_desc if job_desc.strip() else ""}

RESUME:
{resume_text}
"""
            with st.spinner("Rewriting..."):
                try:
                    result = ask_gemini(prompt, model_name)
                    st.markdown(f'<div class="glass">{""}</div>', unsafe_allow_html=True)
                    st.markdown(result)
                    st.download_button("⬇️ Download as .md", result, "improved_resume.md")
                except Exception as e:
                    st.error(f"Something went wrong: {e}")

# ---- Tab 3: Cover Letter ----
with tab3:
    st.markdown("Generate a tailored cover letter. A job description works best here.")
    company = st.text_input("Company name (optional)")
    if st.button("Write cover letter", key="btn_cover"):
        if validate():
            prompt = f"""
Write a compelling one-page cover letter in a {tone.lower()} tone.
Company: {company or "the company"}.
Base it ONLY on facts in the resume; do not invent experience.
{"Match it to this job description:" + chr(10) + job_desc if job_desc.strip() else ""}

RESUME:
{resume_text}
"""
            with st.spinner("Writing..."):
                try:
                    result = ask_gemini(prompt, model_name)
                    st.markdown(result)
                    st.download_button("⬇️ Download as .txt", result, "cover_letter.txt")
                except Exception as e:
                    st.error(f"Something went wrong: {e}")

# ---- Tab 4: Interview Prep ----
with tab4:
    st.markdown("Practice questions based on your resume and the target role.")
    n_q = st.slider("Number of questions", 5, 15, 8)
    if st.button("Generate interview questions", key="btn_interview"):
        if validate():
            prompt = f"""
Create {n_q} likely interview questions for this candidate
{"applying to the job below" if job_desc.strip() else "based on their resume"}.
Mix technical, behavioral and resume-specific questions. For each, give a short
"what a strong answer includes" tip. Use Markdown with numbering.

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_desc if job_desc.strip() else "Not provided"}
"""
            with st.spinner("Preparing questions..."):
                try:
                    st.markdown(ask_gemini(prompt, model_name))
                except Exception as e:
                    st.error(f"Something went wrong: {e}")

st.markdown(
    "<p style='text-align:center;color:#6c6c99;margin-top:2rem'>Built with Streamlit + Google Gemini ✨</p>",
    unsafe_allow_html=True,
)
