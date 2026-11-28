import streamlit as st
import time
from src.agents.agent import build_search_agent, build_reader_agent, writer_chain, critic_chain

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Multi-Agent Research Assistant",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --page: #f5f7fb;
    --surface: #ffffff;
    --surface-soft: #f8fafc;
    --text: #172033;
    --muted: #5b6577;
    --border: #e2e8f0;
    --accent: #2563eb;
    --accent-soft: #eff6ff;
}

html, body, [class*="css"], [data-testid="stAppViewContainer"] {
    font-family: 'Inter', sans-serif !important;
    color: var(--text) !important;
}
.stApp {
    background: var(--page) !important;
    color: var(--text) !important;
}
[data-testid="stAppViewContainer"] *,
[data-testid="stMarkdownContainer"],
[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] span,
[data-testid="stWidgetLabel"] p,
[data-testid="stText"] {
    color: var(--text);
}
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 2rem 3rem 4rem; max-width: 1200px; }

.hero { text-align: center; padding: 3rem 0 2.2rem; }
.hero-eyebrow {
    font-size: .72rem; font-weight: 700; letter-spacing: .18em;
    text-transform: uppercase; color: var(--accent); margin-bottom: 1rem;
}
.hero h1 {
    font-size: clamp(2.5rem, 5vw, 4.2rem); font-weight: 800;
    line-height: 1.05; letter-spacing: -.045em; color: #111827; margin: 0 0 1rem;
}
.hero h1 span { color: var(--accent); }
.hero-sub { font-size: 1.02rem; font-weight: 400; color: var(--muted);
    max-width: 560px; margin: 0 auto; line-height: 1.7; }
.divider { height: 1px; background: var(--border); margin: 1.8rem 0; }

.input-card {
    background: var(--surface); border: 1px solid var(--border); border-radius: 18px;
    padding: 1.8rem 2rem; margin-bottom: 1.5rem;
    box-shadow: 0 8px 24px rgba(15, 23, 42, .05);
}
[data-testid="stTextInput"] label,
[data-testid="stTextInput"] label p {
    color: #273449 !important; font-weight: 700 !important; font-size: .9rem !important;
}
[data-testid="stTextInput"] [data-baseweb="input"],
[data-testid="stTextInput"] [data-baseweb="input"] > div {
    background: #ffffff !important; border: 1px solid #cbd5e1 !important;
    border-radius: 10px !important; box-shadow: none !important;
}
[data-testid="stTextInput"] input,
.stTextInput input,
div[data-baseweb="input"] input {
    background: #ffffff !important; color: #111827 !important;
    -webkit-text-fill-color: #111827 !important; caret-color: #2563eb !important;
    opacity: 1 !important; font-family: 'Inter', sans-serif !important;
    font-size: 1rem !important; padding: .75rem .9rem !important;
    border: 0 !important; border-radius: 10px !important;
}
[data-testid="stTextInput"] input::placeholder {
    color: #8993a4 !important; -webkit-text-fill-color: #8993a4 !important; opacity: 1 !important;
}
[data-testid="stTextInput"] [data-baseweb="input"]:focus-within {
    border-color: var(--accent) !important; box-shadow: 0 0 0 3px rgba(37,99,235,.12) !important;
}
[data-testid="stTextInput"] input:-webkit-autofill,
[data-testid="stTextInput"] input:-webkit-autofill:hover,
[data-testid="stTextInput"] input:-webkit-autofill:focus {
    -webkit-text-fill-color: #111827 !important;
    -webkit-box-shadow: 0 0 0 1000px #ffffff inset !important;
}

.stButton > button, [data-testid="stDownloadButton"] button {
    background: var(--accent) !important; color: #ffffff !important;
    border: 1px solid var(--accent) !important; border-radius: 10px !important;
    font-family: 'Inter', sans-serif !important; font-weight: 700 !important;
    padding: .72rem 1.4rem !important; box-shadow: 0 4px 12px rgba(37,99,235,.16) !important;
}
.stButton > button p, [data-testid="stDownloadButton"] button p { color: #ffffff !important; }
.stButton > button:hover, [data-testid="stDownloadButton"] button:hover {
    background: #1d4ed8 !important; border-color: #1d4ed8 !important;
}

.step-card {
    background: var(--surface); border: 1px solid var(--border); border-radius: 14px;
    padding: 1.25rem 1.4rem; margin-bottom: 1rem; position: relative;
    box-shadow: 0 4px 14px rgba(15,23,42,.035); transition: all .2s ease;
}
.step-card:hover { border-color: #bfdbfe; transform: translateY(-1px); }
.step-card.active { border-color: #60a5fa; background: #eff6ff; }
.step-card.done { border-color: #86efac; background: #f0fdf4; }
.step-card::before { content: ''; position: absolute; left: 0; top: 0; bottom: 0;
    width: 4px; border-radius: 14px 0 0 14px; background: #e2e8f0; }
.step-card.active::before { background: #2563eb; }
.step-card.done::before { background: #16a34a; }
.step-header { display: flex; align-items: center; gap: .8rem; margin-bottom: .3rem; }
.step-num { font-size: .72rem; font-weight: 700; color: #2563eb; }
.step-title { font-size: 1rem; font-weight: 700; color: #172033; }
.step-status { margin-left: auto; font-size: .68rem; font-weight: 700; letter-spacing: .06em; }
.status-waiting { color: #64748b; }
.status-running { color: #2563eb; }
.status-done { color: #15803d; }

.result-panel, .report-panel, .feedback-panel {
    background: var(--surface); border: 1px solid var(--border); border-radius: 16px;
    padding: 1.5rem 1.7rem; margin: 1rem 0 1.4rem;
    box-shadow: 0 5px 18px rgba(15,23,42,.035);
}
.result-panel-title, .panel-label {
    font-size: .75rem; font-weight: 800; letter-spacing: .08em;
    text-transform: uppercase; color: #2563eb; margin-bottom: 1rem;
    padding-bottom: .7rem; border-bottom: 1px solid var(--border);
}
.panel-label.green { color: #15803d; }
.result-content { font-size: .94rem; line-height: 1.75; color: #1f2937;
    white-space: pre-wrap; font-family: 'Inter', sans-serif; }
.report-panel [data-testid="stMarkdownContainer"],
.feedback-panel [data-testid="stMarkdownContainer"] { color: #172033 !important; }
.stSpinner > div { color: var(--accent) !important; }

[data-testid="stExpander"] {
    background: #ffffff !important; border: 1px solid var(--border) !important;
    border-radius: 12px !important;
}
[data-testid="stExpander"] summary,
[data-testid="stExpander"] summary p { color: #273449 !important; font-weight: 600 !important; }
.section-heading { font-size: 1.4rem; font-weight: 800; color: #172033; margin: 1.8rem 0 1rem; }
.notice { font-size: .75rem; color: #64748b; text-align: center; margin-top: 2.5rem; letter-spacing: .03em; }

/* Keep Streamlit alerts and captions readable on the light theme. */
[data-testid="stAlert"] *, [data-testid="stCaptionContainer"] *,
small, .stMarkdown { color: #273449; }
</style>

""", unsafe_allow_html=True)


# ── Helper: render a step card ────────────────────────────────────────────────
def step_card(num: str, title: str, state: str, desc: str = ""):
    status_map = {
        "waiting": ("WAITING", "status-waiting"),
        "running": ("● RUNNING", "status-running"),
        "done":    ("✓ DONE",   "status-done"),
    }

    label, cls = status_map.get(state, ("", ""))
    card_cls = {"running": "active", "done": "done"}.get(state, "")

    st.markdown(f"""
    <div class="step-card {card_cls}">
        <div class="step-header">
            <span class="step-num">{num}</span>
            <span class="step-title">{title}</span>
            <span class="step-status {cls}">{label}</span>
        </div>
        {"<div style='font-size:0.82rem;color:#64748b;margin-top:0.3rem;'>"+desc+"</div>" if desc else ""}
    </div>
    """, unsafe_allow_html=True)


# ── Session state init ────────────────────────────────────────────────────────
for key in ("results", "running", "done"):
    if key not in st.session_state:
        st.session_state[key] = {} if key == "results" else False


# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
    <div class="hero-eyebrow">Multi-Agent AI System</div>
    <h1>Researcher<span>Agent</span></h1>
    <p class="hero-sub">
        Four specialized AI agents collaborate — searching, scraping, writing,
        and critiquing — to deliver a polished research report on any topic.
    </p>
</div>

<div class="divider"></div>
""", unsafe_allow_html=True)


# ── Layout: input left, pipeline right ───────────────────────────────────────
col_input, col_spacer, col_pipeline = st.columns([5, 0.5, 4])

with col_input:

    st.markdown('<div class="input-card">', unsafe_allow_html=True)

    topic = st.text_input(
        "Research Topic",
        placeholder="e.g. Roadmap for AGI development in next 5 years",
        key="topic_input",
        label_visibility="visible",
    )

    run_btn = st.button(
        "⚡ Run Research Pipeline",
        use_container_width=True
    )

    st.markdown('</div>', unsafe_allow_html=True)

    # Example chips
    st.markdown("""
    <div style="display:flex;gap:0.5rem;flex-wrap:wrap;margin-bottom:1.5rem;">
        <span style="font-family:'DM Mono',monospace;font-size:0.68rem;color:#64748b;letter-spacing:0.1em;">
            TRY →
        </span>
    """, unsafe_allow_html=True)

    examples = [
        "Future of LLM in Tech Industry",
        "All Lastest AI Agents in 2026",
        "Roadmap for AGI development in next 5 years",
    ]

    for ex in examples:
        st.markdown(f"""
        <span style="
            background:#f8fafc;
            border:1px solid #e2e8f0;
            border-radius:8px;
            padding:0.35rem 0.8rem;
            font-size:0.75rem;
            color:#273449;
            font-family:'Inter',sans-serif;
            cursor:default;
        ">
            {ex}
        </span>
        """, unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)

with col_pipeline:

    st.markdown(
        '<div class="section-heading">Pipeline</div>',
        unsafe_allow_html=True
    )

    r = st.session_state.results
    done = st.session_state.done

    def s(step):

        if not r:
            return "waiting"

        steps = ["search", "reader", "writer", "critic"]

        if step in r:
            return "done"

        if st.session_state.running:
            for k in steps:
                if k not in r:
                    return "running" if k == step else "waiting"

        return "waiting"

    step_card(
        "01",
        "Search Agent",
        s("search"),
        "Gathers recent web information"
    )

    step_card(
        "02",
        "Reader Agent",
        s("reader"),
        "Scrapes & extracts deep content"
    )

    step_card(
        "03",
        "Writer Chain",
        s("writer"),
        "Drafts the full research report"
    )

    step_card(
        "04",
        "Critic Chain",
        s("critic"),
        "Reviews & scores the report"
    )


# ── Run pipeline ──────────────────────────────────────────────────────────────
if run_btn:

    if not topic.strip():
        st.warning("Please enter a research topic first.")

    else:
        st.session_state.results = {}
        st.session_state.running = True
        st.session_state.done = False
        st.rerun()


if st.session_state.running and not st.session_state.done:

    results = {}
    topic_val = st.session_state.topic_input

    # ── Step 1: Search ──
    with st.spinner("🔍 Search Agent is working…"):

        search_agent = build_search_agent()

        sr = search_agent.invoke({
            "messages": [
                ("user",
                 f"Find recent, reliable and detailed information about: {topic_val}")
            ]
        })

        results["search"] = sr["messages"][-1].content
        st.session_state.results = dict(results)

    # ── Step 2: Reader ──
    with st.spinner("📄 Reader Agent is scraping top resources…"):

        reader_agent = build_reader_agent()

        rr = reader_agent.invoke({
            "messages": [(
                "user",
                f"Based on the following search results about '{topic_val}', "
                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                f"Search Results:\n{results['search'][:800]}"
            )]
        })

        results["reader"] = rr["messages"][-1].content
        st.session_state.results = dict(results)

    # ── Step 3: Writer ──
    with st.spinner("✍️ Writer is drafting the report…"):

        research_combined = (
            f"SEARCH RESULTS:\n{results['search']}\n\n"
            f"DETAILED SCRAPED CONTENT:\n{results['reader']}"
        )

        results["writer"] = writer_chain.invoke({
            "topic": topic_val,
            "research": research_combined
        })

        st.session_state.results = dict(results)

    # ── Step 4: Critic ──
    with st.spinner("🧐 Critic is reviewing the report…"):

        results["critic"] = critic_chain.invoke({
            "report": results["writer"]
        })

        st.session_state.results = dict(results)

    st.session_state.running = False
    st.session_state.done = True

    st.rerun()


# ── Results display ───────────────────────────────────────────────────────────
r = st.session_state.results

if r:

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="section-heading">Results</div>',
        unsafe_allow_html=True
    )

    # Raw outputs
    if "search" in r:
        with st.expander("🔍 Search Results (raw)", expanded=False):

            st.markdown(
                f'''
                <div class="result-panel">
                    <div class="result-panel-title">
                        Search Agent Output
                    </div>

                    <div class="result-content">
                        {r["search"]}
                    </div>
                </div>
                ''',
                unsafe_allow_html=True
            )

    if "reader" in r:
        with st.expander("📄 Scraped Content (raw)", expanded=False):

            st.markdown(
                f'''
                <div class="result-panel">
                    <div class="result-panel-title">
                        Reader Agent Output
                    </div>

                    <div class="result-content">
                        {r["reader"]}
                    </div>
                </div>
                ''',
                unsafe_allow_html=True
            )

    # Final report
    if "writer" in r:

        st.markdown("""
        <div class="report-panel">
            <div class="panel-label orange">
                📝 Final Research Report
            </div>
        """, unsafe_allow_html=True)

        st.markdown(r["writer"])

        st.markdown("</div>", unsafe_allow_html=True)

        # Download button
        st.download_button(
            label="⬇ Download Report (.md)",
            data=r["writer"],
            file_name=f"research_report_{int(time.time())}.md",
            mime="text/markdown",
        )

    # Critic feedback
    if "critic" in r:

        st.markdown("""
        <div class="feedback-panel">
            <div class="panel-label green">
                🧐 Critic Feedback
            </div>
        """, unsafe_allow_html=True)

        st.markdown(r["critic"])

        st.markdown("</div>", unsafe_allow_html=True)


# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="notice">
    ResearchAgent · Powered by LangChain multi-agent pipeline · Built with Streamlit
</div>
""", unsafe_allow_html=True)