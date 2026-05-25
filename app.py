"""
PersonaForge · Generative Audience Intelligence & Content Brief Engine
Main Streamlit application entry point.
"""

import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime
from pathlib import Path

# Page config — must be first Streamlit call
st.set_page_config(
    page_title="PersonaForge",
    page_icon="🧬",
    layout="wide",
    initial_sidebar_state="expanded",
)

from src.pipeline import PersonaForgePipeline
from src.exporter import export_personas_to_pdf, export_brief_to_docx
from src.utils import load_sample_data, validate_csv

# ── Styling ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;1,9..40,300&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

.stApp {
    background: #0a0a0f;
    color: #e8e6f0;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #12121a !important;
    border-right: 1px solid #1e1e2e;
}

/* Hero header */
.pf-hero {
    background: linear-gradient(135deg, #0d0d1a 0%, #12102a 50%, #0a1628 100%);
    border: 1px solid #2a2a4a;
    border-radius: 16px;
    padding: 2.5rem 3rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}
.pf-hero::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -20%;
    width: 400px;
    height: 400px;
    background: radial-gradient(circle, rgba(99,60,255,0.15) 0%, transparent 70%);
    pointer-events: none;
}
.pf-hero-title {
    font-family: 'Syne', sans-serif;
    font-size: 2.6rem;
    font-weight: 800;
    color: #ffffff;
    margin: 0 0 0.5rem 0;
    letter-spacing: -0.03em;
}
.pf-hero-subtitle {
    color: #8b8ba0;
    font-size: 1.05rem;
    font-weight: 300;
    margin: 0;
    max-width: 560px;
    line-height: 1.6;
}
.pf-badge {
    display: inline-block;
    background: rgba(99,60,255,0.2);
    border: 1px solid rgba(99,60,255,0.4);
    color: #a78bfa;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.1em;
    text-transform: uppercase;
    padding: 0.25rem 0.75rem;
    border-radius: 100px;
    margin-bottom: 1rem;
}

/* Cards */
.pf-card {
    background: #12121a;
    border: 1px solid #1e1e2e;
    border-radius: 12px;
    padding: 1.5rem;
    margin-bottom: 1rem;
}
.pf-card-title {
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    color: #c4c0e0;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    margin-bottom: 0.75rem;
}

/* Persona card */
.persona-card {
    background: linear-gradient(145deg, #14142a, #0e0e1e);
    border: 1px solid #2a2a4a;
    border-radius: 16px;
    padding: 2rem;
    margin-bottom: 1.5rem;
    position: relative;
}
.persona-name {
    font-family: 'Syne', sans-serif;
    font-size: 1.6rem;
    font-weight: 800;
    color: #e0deff;
    margin: 0 0 0.25rem 0;
}
.persona-archetype {
    color: #7c6ff7;
    font-size: 0.9rem;
    font-weight: 500;
    margin-bottom: 1.25rem;
}
.persona-tag {
    display: inline-block;
    background: rgba(124,111,247,0.15);
    border: 1px solid rgba(124,111,247,0.3);
    color: #a78bfa;
    font-size: 0.78rem;
    padding: 0.2rem 0.6rem;
    border-radius: 6px;
    margin: 0.2rem;
}
.pain-tag {
    background: rgba(239,68,68,0.1);
    border: 1px solid rgba(239,68,68,0.25);
    color: #f87171;
}
.goal-tag {
    background: rgba(34,197,94,0.1);
    border: 1px solid rgba(34,197,94,0.25);
    color: #4ade80;
}

/* Metric row */
.metric-row {
    display: flex;
    gap: 1rem;
    margin-bottom: 1.5rem;
}
.metric-box {
    flex: 1;
    background: #12121a;
    border: 1px solid #1e1e2e;
    border-radius: 10px;
    padding: 1rem 1.25rem;
    text-align: center;
}
.metric-value {
    font-family: 'Syne', sans-serif;
    font-size: 1.8rem;
    font-weight: 800;
    color: #7c6ff7;
}
.metric-label {
    font-size: 0.78rem;
    color: #6b6b85;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

/* Step indicator */
.step-pill {
    background: rgba(124,111,247,0.15);
    border: 1px solid rgba(124,111,247,0.35);
    color: #a78bfa;
    border-radius: 100px;
    padding: 0.3rem 1rem;
    font-size: 0.8rem;
    font-weight: 600;
    display: inline-block;
    margin-bottom: 0.75rem;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(135deg, #5b3ff7, #7c6ff7) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    padding: 0.6rem 1.5rem !important;
    transition: all 0.2s ease !important;
}
.stButton > button:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 8px 24px rgba(91,63,247,0.35) !important;
}

/* Dividers */
hr { border-color: #1e1e2e !important; }

/* Expanders */
.streamlit-expanderHeader {
    background: #12121a !important;
    border: 1px solid #1e1e2e !important;
    border-radius: 8px !important;
    color: #c4c0e0 !important;
    font-family: 'Syne', sans-serif !important;
}

/* Progress bar */
.stProgress > div > div > div > div {
    background: linear-gradient(90deg, #5b3ff7, #a78bfa) !important;
}

/* Selectbox / inputs */
.stSelectbox > div > div,
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: #12121a !important;
    border: 1px solid #2a2a4a !important;
    color: #e8e6f0 !important;
    border-radius: 8px !important;
}

.stSuccess {
    background: rgba(34,197,94,0.1) !important;
    border: 1px solid rgba(34,197,94,0.25) !important;
    border-radius: 8px !important;
}
.stWarning {
    background: rgba(251,191,36,0.1) !important;
    border: 1px solid rgba(251,191,36,0.25) !important;
    border-radius: 8px !important;
}
.stError {
    background: rgba(239,68,68,0.1) !important;
    border: 1px solid rgba(239,68,68,0.25) !important;
    border-radius: 8px !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    background: #12121a;
    border-radius: 10px;
    padding: 4px;
    border: 1px solid #1e1e2e;
}
.stTabs [data-baseweb="tab"] {
    color: #6b6b85 !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 500 !important;
}
.stTabs [aria-selected="true"] {
    background: rgba(124,111,247,0.2) !important;
    color: #a78bfa !important;
    border-radius: 7px !important;
}

/* File uploader */
[data-testid="stFileUploader"] {
    border: 2px dashed #2a2a4a !important;
    border-radius: 12px !important;
    background: #0d0d1a !important;
}
</style>
""", unsafe_allow_html=True)


# ── Session state init ────────────────────────────────────────────────────────
def init_session():
    defaults = {
        "personas": None,
        "content_brief": None,
        "raw_df": None,
        "pipeline_ran": False,
        "api_key_set": False,
        "run_time": None,
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_session()


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="padding: 0.5rem 0 1.5rem; border-bottom: 1px solid #1e1e2e; margin-bottom: 1.5rem;">
        <div style="font-family: 'Syne', sans-serif; font-size: 1.3rem; font-weight: 800; color: #e0deff;">
            🧬 PersonaForge
        </div>
        <div style="color: #6b6b85; font-size: 0.78rem; margin-top: 0.2rem;">
            Audience Intelligence Engine v1.0
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("**⚙️ Configuration**")

    api_key = st.text_input(
        "OpenAI API Key",
        type="password",
        placeholder="sk-...",
        help="Your OpenAI API key — stored only in this session, never saved to disk.",
    )
    if api_key:
        os.environ["OPENAI_API_KEY"] = api_key
        st.session_state.api_key_set = True
        st.success("✓ API key loaded")

    st.markdown("---")

    model = st.selectbox(
        "Model",
        ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo"],
        index=0,
        help="GPT-4o gives best persona quality. gpt-4o-mini is faster and cheaper."
    )

    num_personas = st.slider(
        "Number of Personas",
        min_value=2, max_value=6, value=3,
        help="How many distinct buyer personas to synthesise."
    )

    brand_context = st.text_area(
        "Brand / Campaign Context (optional)",
        placeholder="e.g. B2B SaaS for HR teams, Q3 campaign promoting new onboarding module…",
        height=100,
        help="Give the AI context about your brand to make outputs more targeted."
    )

    tone_of_voice = st.selectbox(
        "Content Tone",
        ["Professional & Authoritative", "Conversational & Warm",
         "Bold & Provocative", "Empathetic & Supportive", "Data-Driven & Analytical"],
        help="Guides the content brief tone recommendations."
    )

    st.markdown("---")
    st.markdown("""
    <div style="color: #4a4a65; font-size: 0.72rem; line-height: 1.6;">
        <strong style="color: #6b6b85;">How it works</strong><br>
        1. Upload your Brandwatch / social listening CSV<br>
        2. PersonaForge chunks & embeds the data<br>
        3. LangChain pipeline clusters themes<br>
        4. GPT-4o synthesises personas + brief<br>
        5. Download strategy-ready outputs
    </div>
    """, unsafe_allow_html=True)


# ── Main UI ───────────────────────────────────────────────────────────────────

# Hero
st.markdown("""
<div class="pf-hero">
    <div class="pf-badge">🧬 Generative Audience Intelligence</div>
    <div class="pf-hero-title">PersonaForge</div>
    <p class="pf-hero-subtitle">
        Transform raw social listening exports into high-fidelity buyer personas and 
        campaign content briefs — in under 12 minutes.
    </p>
</div>
""", unsafe_allow_html=True)

# Tabs
tab_upload, tab_results, tab_brief, tab_export = st.tabs([
    "📂  Upload & Configure",
    "🧬  Personas",
    "📋  Content Brief",
    "⬇️  Export",
])


# ── TAB 1: Upload ─────────────────────────────────────────────────────────────
with tab_upload:
    col1, col2 = st.columns([3, 2], gap="large")

    with col1:
        st.markdown('<div class="step-pill">Step 1 · Data Input</div>', unsafe_allow_html=True)
        st.markdown("### Upload Social Listening Data")
        st.markdown(
            "<p style='color:#6b6b85; font-size:0.9rem;'>Accepts Brandwatch CSV exports, Sprout Social, "
            "Mention, or any structured social listening export. "
            "Columns can include: text, author, date, sentiment, reach, platform, topic, etc.</p>",
            unsafe_allow_html=True,
        )

        uploaded_file = st.file_uploader(
            "Drop your CSV here",
            type=["csv"],
            label_visibility="collapsed",
        )

        st.markdown("**— or —**")
        use_sample = st.checkbox(
            "Use built-in sample dataset (Brandwatch-style, 500 rows)",
            value=False,
        )

        if uploaded_file:
            try:
                df = pd.read_csv(uploaded_file)
                is_valid, msg, text_col = validate_csv(df)
                if is_valid:
                    st.session_state.raw_df = df
                    st.session_state.text_col = text_col
                    st.success(f"✓ Loaded **{len(df):,} rows** · text column: `{text_col}`")
                else:
                    st.error(f"CSV issue: {msg}")
            except Exception as e:
                st.error(f"Could not read file: {e}")

        elif use_sample:
            df = load_sample_data()
            st.session_state.raw_df = df
            st.session_state.text_col = "text"
            st.success(f"✓ Sample data loaded — **{len(df):,} rows**")

        if st.session_state.raw_df is not None:
            with st.expander("📊 Preview data"):
                st.dataframe(
                    st.session_state.raw_df.head(10),
                    use_container_width=True,
                )

    with col2:
        st.markdown('<div class="step-pill">Step 2 · Run Pipeline</div>', unsafe_allow_html=True)
        st.markdown("### Generate Intelligence")

        st.markdown("""
        <div class="pf-card">
            <div class="pf-card-title">What you'll get</div>
            <ul style="color:#8b8ba0; font-size:0.88rem; line-height:2; margin:0; padding-left:1.2rem;">
                <li>High-fidelity buyer personas with psychographics</li>
                <li>Pain points, goals & objections per segment</li>
                <li>Preferred channels & content formats</li>
                <li>Full content brief with messaging pillars</li>
                <li>SEO keyword suggestions per persona</li>
                <li>Exportable PDF + DOCX outputs</li>
            </ul>
        </div>
        """, unsafe_allow_html=True)

        ready = st.session_state.raw_df is not None and st.session_state.api_key_set

        if not st.session_state.api_key_set:
            st.warning("⚠️ Add your OpenAI API key in the sidebar to proceed.")
        if st.session_state.raw_df is None:
            st.warning("⚠️ Upload a CSV or enable the sample dataset.")

        if st.button("🚀  Run PersonaForge", disabled=not ready, use_container_width=True):
            start = datetime.now()
            with st.spinner(""):
                progress = st.progress(0, text="Initialising pipeline…")

                try:
                    pipeline = PersonaForgePipeline(
                        model=model,
                        num_personas=num_personas,
                        brand_context=brand_context,
                        tone=tone_of_voice,
                    )

                    progress.progress(15, text="Chunking & preprocessing text…")
                    pipeline.preprocess(
                        df=st.session_state.raw_df,
                        text_col=st.session_state.text_col,
                    )

                    progress.progress(35, text="Clustering conversation themes…")
                    pipeline.cluster_themes()

                    progress.progress(60, text="Synthesising buyer personas with GPT-4o…")
                    personas = pipeline.generate_personas()

                    progress.progress(80, text="Drafting content brief…")
                    brief = pipeline.generate_content_brief(personas)

                    progress.progress(100, text="Done!")

                    st.session_state.personas = personas
                    st.session_state.content_brief = brief
                    st.session_state.pipeline_ran = True
                    st.session_state.run_time = (datetime.now() - start).seconds

                    st.success(
                        f"✓ PersonaForge completed in **{st.session_state.run_time}s** — "
                        f"switch to the **Personas** and **Content Brief** tabs to explore outputs."
                    )

                except Exception as e:
                    st.error(f"Pipeline error: {e}")
                    st.markdown(
                        "<small style='color:#6b6b85;'>Check your API key, ensure the CSV has "
                        "a text/content column, and try again.</small>",
                        unsafe_allow_html=True,
                    )


# ── TAB 2: Personas ───────────────────────────────────────────────────────────
with tab_results:
    if not st.session_state.pipeline_ran:
        st.markdown("""
        <div style="text-align:center; padding: 4rem 2rem; color: #4a4a65;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">🧬</div>
            <div style="font-family: 'Syne', sans-serif; font-size: 1.2rem; color: #6b6b85;">
                Run the pipeline to generate personas
            </div>
            <div style="font-size: 0.85rem; margin-top: 0.5rem;">
                Go to the Upload tab, add your data and API key, then click Run PersonaForge.
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        personas = st.session_state.personas

        # Summary metrics
        st.markdown(f"""
        <div class="metric-row">
            <div class="metric-box">
                <div class="metric-value">{len(personas)}</div>
                <div class="metric-label">Personas Created</div>
            </div>
            <div class="metric-box">
                <div class="metric-value">{st.session_state.run_time}s</div>
                <div class="metric-label">Total Run Time</div>
            </div>
            <div class="metric-box">
                <div class="metric-value">{len(st.session_state.raw_df):,}</div>
                <div class="metric-label">Rows Analysed</div>
            </div>
            <div class="metric-box">
                <div class="metric-value">GPT-4o</div>
                <div class="metric-label">Model Used</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("---")

        for i, p in enumerate(personas):
            with st.expander(f"🧬  {p.get('name', f'Persona {i+1}')}  ·  {p.get('archetype', '')}", expanded=(i == 0)):
                c1, c2 = st.columns([2, 1], gap="large")

                with c1:
                    st.markdown(f"**Bio**")
                    st.markdown(f"<p style='color:#b0adc8; line-height:1.7;'>{p.get('bio', '')}</p>", unsafe_allow_html=True)

                    st.markdown("**Pain Points**")
                    tags_html = " ".join(
                        f'<span class="persona-tag pain-tag">{pt}</span>'
                        for pt in p.get("pain_points", [])
                    )
                    st.markdown(tags_html, unsafe_allow_html=True)

                    st.markdown("<br>**Goals & Motivations**", unsafe_allow_html=True)
                    tags_html = " ".join(
                        f'<span class="persona-tag goal-tag">{g}</span>'
                        for g in p.get("goals", [])
                    )
                    st.markdown(tags_html, unsafe_allow_html=True)

                    st.markdown("<br>**Key Objections**", unsafe_allow_html=True)
                    for obj in p.get("objections", []):
                        st.markdown(f"<p style='color:#8b8ba0; font-size:0.9rem; margin:0.3rem 0;'>💬 {obj}</p>", unsafe_allow_html=True)

                with c2:
                    st.markdown("**Demographics**")
                    demo = p.get("demographics", {})
                    for k, v in demo.items():
                        st.markdown(
                            f"<div style='margin-bottom:0.4rem;'>"
                            f"<span style='color:#5b5b75; font-size:0.78rem; text-transform:uppercase; "
                            f"letter-spacing:0.08em;'>{k}</span><br>"
                            f"<span style='color:#c4c0e0; font-size:0.9rem;'>{v}</span></div>",
                            unsafe_allow_html=True,
                        )

                    st.markdown("<br>**Preferred Channels**", unsafe_allow_html=True)
                    tags_html = " ".join(
                        f'<span class="persona-tag">{ch}</span>'
                        for ch in p.get("channels", [])
                    )
                    st.markdown(tags_html, unsafe_allow_html=True)

                    st.markdown("<br>**Content Formats**", unsafe_allow_html=True)
                    tags_html = " ".join(
                        f'<span class="persona-tag">{cf}</span>'
                        for cf in p.get("content_formats", [])
                    )
                    st.markdown(tags_html, unsafe_allow_html=True)

                    st.markdown("<br>**Influence Score**", unsafe_allow_html=True)
                    score = p.get("influence_score", 7)
                    st.progress(score / 10, text=f"{score}/10")


# ── TAB 3: Content Brief ──────────────────────────────────────────────────────
with tab_brief:
    if not st.session_state.pipeline_ran:
        st.markdown("""
        <div style="text-align:center; padding: 4rem 2rem; color: #4a4a65;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">📋</div>
            <div style="font-family: 'Syne', sans-serif; font-size: 1.2rem; color: #6b6b85;">
                Run the pipeline first to generate your content brief
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        brief = st.session_state.content_brief

        st.markdown("### 📋 Campaign Content Brief")
        st.markdown(
            f"<p style='color:#8b8ba0;'>{brief.get('overview', '')}</p>",
            unsafe_allow_html=True,
        )
        st.markdown("---")

        b1, b2 = st.columns(2, gap="large")
        with b1:
            st.markdown("#### 🎯 Campaign Objectives")
            for obj in brief.get("objectives", []):
                st.markdown(f"<p style='color:#b0adc8; font-size:0.9rem;'>→ {obj}</p>", unsafe_allow_html=True)

            st.markdown("#### 💡 Messaging Pillars")
            for i, pillar in enumerate(brief.get("messaging_pillars", []), 1):
                st.markdown(f"""
                <div class="pf-card" style="margin-bottom:0.75rem;">
                    <div style="font-family:'Syne',sans-serif; font-weight:700; color:#a78bfa; 
                                margin-bottom:0.4rem;">Pillar {i} · {pillar.get('title','')}</div>
                    <div style="color:#8b8ba0; font-size:0.88rem; line-height:1.6;">
                        {pillar.get('description','')}
                    </div>
                </div>
                """, unsafe_allow_html=True)

        with b2:
            st.markdown("#### 📣 Channel Strategy")
            for ch in brief.get("channel_strategy", []):
                st.markdown(f"""
                <div class="pf-card" style="padding:1rem 1.25rem; margin-bottom:0.5rem;">
                    <div style="font-weight:600; color:#c4c0e0; margin-bottom:0.25rem;">
                        {ch.get('channel','')}
                    </div>
                    <div style="color:#6b6b85; font-size:0.85rem;">{ch.get('rationale','')}</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("#### 🔑 SEO & Topic Clusters")
            keywords = brief.get("keywords", [])
            tags_html = " ".join(
                f'<span class="persona-tag" style="margin:0.2rem;">{kw}</span>'
                for kw in keywords
            )
            st.markdown(tags_html, unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("#### ✍️ Content Formats & Cadence")
        for item in brief.get("content_calendar", []):
            cols = st.columns([2, 2, 1])
            cols[0].markdown(f"**{item.get('format', '')}**")
            cols[1].markdown(f"<span style='color:#8b8ba0;'>{item.get('angle', '')}</span>", unsafe_allow_html=True)
            cols[2].markdown(f"<span class='persona-tag'>{item.get('cadence', '')}</span>", unsafe_allow_html=True)

        st.markdown("---")
        st.markdown("#### 📊 Success Metrics")
        m_cols = st.columns(len(brief.get("kpis", [])))
        for col, kpi in zip(m_cols, brief.get("kpis", [])):
            col.markdown(f"""
            <div class="metric-box">
                <div style="font-family:'Syne',sans-serif; font-size:1.1rem; font-weight:800; color:#7c6ff7;">
                    {kpi.get('target','')}
                </div>
                <div style="font-size:0.75rem; color:#5b5b75; text-transform:uppercase; letter-spacing:0.08em;">
                    {kpi.get('metric','')}
                </div>
            </div>
            """, unsafe_allow_html=True)


# ── TAB 4: Export ─────────────────────────────────────────────────────────────
with tab_export:
    if not st.session_state.pipeline_ran:
        st.markdown("""
        <div style="text-align:center; padding: 4rem 2rem; color: #4a4a65;">
            <div style="font-size: 3rem; margin-bottom: 1rem;">⬇️</div>
            <div style="font-family: 'Syne', sans-serif; font-size: 1.2rem; color: #6b6b85;">
                Generate your personas first to unlock exports
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown("### ⬇️ Export Outputs")
        st.markdown(
            "<p style='color:#8b8ba0;'>Download strategy-ready files to drop directly into your client decks.</p>",
            unsafe_allow_html=True,
        )

        e1, e2, e3 = st.columns(3, gap="large")

        with e1:
            st.markdown("""
            <div class="pf-card" style="text-align:center; padding: 2rem;">
                <div style="font-size:2.5rem; margin-bottom:0.75rem;">📄</div>
                <div style="font-family:'Syne',sans-serif; font-weight:700; color:#c4c0e0; margin-bottom:0.5rem;">
                    Personas JSON
                </div>
                <div style="color:#6b6b85; font-size:0.83rem; margin-bottom:1.25rem;">
                    Raw structured data for integration with other tools or CRMs
                </div>
            </div>
            """, unsafe_allow_html=True)
            personas_json = json.dumps(
                {"personas": st.session_state.personas, "brief": st.session_state.content_brief},
                indent=2,
            )
            st.download_button(
                "⬇️ Download JSON",
                data=personas_json,
                file_name=f"personaforge_output_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                mime="application/json",
                use_container_width=True,
            )

        with e2:
            st.markdown("""
            <div class="pf-card" style="text-align:center; padding: 2rem;">
                <div style="font-size:2.5rem; margin-bottom:0.75rem;">📊</div>
                <div style="font-family:'Syne',sans-serif; font-weight:700; color:#c4c0e0; margin-bottom:0.5rem;">
                    Personas PDF
                </div>
                <div style="color:#6b6b85; font-size:0.83rem; margin-bottom:1.25rem;">
                    Print-ready persona cards for client presentations
                </div>
            </div>
            """, unsafe_allow_html=True)
            try:
                pdf_bytes = export_personas_to_pdf(st.session_state.personas)
                st.download_button(
                    "⬇️ Download PDF",
                    data=pdf_bytes,
                    file_name=f"personaforge_personas_{datetime.now().strftime('%Y%m%d_%H%M')}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )
            except Exception as e:
                st.error(f"PDF export error: {e}")

        with e3:
            st.markdown("""
            <div class="pf-card" style="text-align:center; padding: 2rem;">
                <div style="font-size:2.5rem; margin-bottom:0.75rem;">📝</div>
                <div style="font-family:'Syne',sans-serif; font-weight:700; color:#c4c0e0; margin-bottom:0.5rem;">
                    Content Brief DOCX
                </div>
                <div style="color:#6b6b85; font-size:0.83rem; margin-bottom:1.25rem;">
                    Formatted Word document ready for agency handoff
                </div>
            </div>
            """, unsafe_allow_html=True)
            try:
                docx_bytes = export_brief_to_docx(st.session_state.content_brief)
                st.download_button(
                    "⬇️ Download DOCX",
                    data=docx_bytes,
                    file_name=f"personaforge_brief_{datetime.now().strftime('%Y%m%d_%H%M')}.docx",
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                    use_container_width=True,
                )
            except Exception as e:
                st.error(f"DOCX export error: {e}")

        st.markdown("---")
        st.markdown("#### 📋 Raw JSON Preview")
        with st.expander("View full output JSON"):
            st.json({"personas": st.session_state.personas, "brief": st.session_state.content_brief})
