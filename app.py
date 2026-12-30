from __future__ import annotations

import html
import streamlit as st
from agentx.config import settings
from agentx.workflow import run_research

st.set_page_config(
    page_title="AgentX — Research Intelligence",
    page_icon="✳",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------- Visual system ----------
st.markdown(r"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Manrope:wght@400;500;600;700;800&display=swap');
:root { --bg:#080b12; --panel:#101622; --panel2:#131c2b; --line:rgba(151,170,205,.14); --muted:#8997ad; --text:#edf3ff; --violet:#9b8cff; --cyan:#65d8e8; --green:#5ee0ad; }
html, body, [class*="css"] { font-family:'Manrope',sans-serif; }
.stApp { background: radial-gradient(ellipse at 78% 0%, rgba(93,75,190,.16), transparent 32%), radial-gradient(ellipse at 5% 40%, rgba(38,139,163,.09), transparent 30%), var(--bg); color:var(--text); }
.block-container { max-width:1440px; padding-top:2.0rem; padding-bottom:4rem; }
[data-testid="stSidebar"] { background:linear-gradient(180deg,#0e1420,#0a0f18); border-right:1px solid var(--line); }
[data-testid="stSidebar"] > div { padding-top:1.7rem; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#aab7cb; }
[data-testid="stTextArea"] textarea { background:#0d1420!important; border:1px solid rgba(151,170,205,.22)!important; border-radius:14px!important; color:#f2f6ff!important; }
[data-testid="stTextArea"] textarea:focus { border-color:var(--violet)!important; box-shadow:0 0 0 1px var(--violet)!important; }
.stButton>button, .stDownloadButton>button { border-radius:12px; border:1px solid rgba(160,145,255,.42); background:linear-gradient(105deg,#7965ed,#4e9fce); color:white; font-weight:800; min-height:2.8rem; transition:all .2s ease; }
.stButton>button:hover, .stDownloadButton>button:hover { border-color:#c5bbff; box-shadow:0 0 24px rgba(126,105,237,.24); transform:translateY(-1px); color:white; }
[data-testid="stSelectbox"]>div>div { background:#0d1420; border-radius:10px; border-color:var(--line); }
hr { border-color:var(--line)!important; }
section[data-testid="stSidebar"] .stSlider { padding-top:.2rem; }
.eyebrow { color:var(--cyan); font:500 .72rem 'DM Mono',monospace; letter-spacing:.17em; text-transform:uppercase; }
.hero-title { font-size:clamp(2.2rem,4vw,3.7rem); line-height:1.05; letter-spacing:-.065em; font-weight:800; margin:.45rem 0 .7rem; color:#f3f6ff; }
.gradient-word { background:linear-gradient(100deg,#b6aaff 10%,#72d9eb 90%); -webkit-background-clip:text; background-clip:text; color:transparent; }
.subtle { color:var(--muted); font-size:.96rem; line-height:1.7; }
.panel { background:linear-gradient(145deg,rgba(20,29,44,.94),rgba(13,19,30,.94)); border:1px solid var(--line); border-radius:18px; padding:19px 21px; box-shadow:0 14px 40px rgba(0,0,0,.12); }
.panel-kicker { color:#8e9bb1; font:500 .68rem 'DM Mono',monospace; letter-spacing:.12em; text-transform:uppercase; }
.panel-value { color:#f0f4ff; font-size:1.55rem; font-weight:800; margin-top:.35rem; }
.panel-note { color:#8e9bb1; font-size:.78rem; margin-top:.15rem; }
.agent-card { background:rgba(16,23,36,.9); border:1px solid var(--line); border-radius:14px; padding:15px; min-height:116px; }
.agent-card.done { border-color:rgba(94,224,173,.32); background:linear-gradient(145deg,rgba(23,54,52,.42),rgba(16,23,36,.9)); }
.agent-card.idle { opacity:.78; }
.agent-num { font:500 .67rem 'DM Mono',monospace; color:#7888a2; }
.agent-name { font-weight:800; color:#e9efff; margin:.38rem 0 .2rem; }
.agent-state { font:500 .68rem 'DM Mono',monospace; color:var(--green); letter-spacing:.06em; }
.agent-state.wait { color:#7888a2; }
.source-card { border-bottom:1px solid var(--line); padding:14px 0; }
.source-title { color:#eaf0ff; font-weight:700; line-height:1.45; }
.source-meta { color:#8997ad; font-size:.76rem; margin:.3rem 0; }
.source-link { color:#8fcde9!important; text-decoration:none; font-size:.82rem; }
.status-pill { display:inline-block; border:1px solid rgba(94,224,173,.28); background:rgba(94,224,173,.08); color:#70e5b8; border-radius:999px; padding:5px 10px; font:500 .68rem 'DM Mono',monospace; }
.callout { border-left:3px solid var(--violet); background:rgba(130,111,240,.08); padding:12px 15px; border-radius:0 10px 10px 0; color:#b9c4d8; font-size:.83rem; }
div[data-testid="stTabs"] button { color:#9eabc0; font-weight:700; }
div[data-testid="stTabs"] button[aria-selected="true"] { color:#c1b7ff; }
footer { visibility:hidden; }
</style>
""", unsafe_allow_html=True)

AGENTS = [
    ("01", "Planner", "Breaks the question into a search strategy"),
    ("02", "Researcher", "Retrieves relevant arXiv literature"),
    ("03", "Analyst", "Finds themes and evidence patterns"),
    ("04", "Verifier", "Checks citation traceability"),
    ("05", "Reporter", "Builds a source-linked report"),
]

if "agentx_result" not in st.session_state:
    st.session_state.agentx_result = None
if "agentx_question" not in st.session_state:
    st.session_state.agentx_question = ""

# ---------- Sidebar ----------
with st.sidebar:
    st.markdown("<div style='display:flex;align-items:center;gap:11px;margin-bottom:22px'><div style='width:39px;height:39px;border-radius:13px;background:linear-gradient(135deg,#8e7bff,#50c6df);display:grid;place-items:center;color:#08101b;font-size:23px;font-weight:900'>✳</div><div><div style='font-size:1.18rem;font-weight:800;color:#f1f4ff;letter-spacing:-.04em'>AgentX</div><div style='font:500 .62rem DM Mono;color:#8291aa;letter-spacing:.12em'>RESEARCH INTELLIGENCE</div></div></div>", unsafe_allow_html=True)
    st.markdown("<div class='eyebrow'>Workspace</div>", unsafe_allow_html=True)
    page = st.radio("Navigation", ["Research workspace", "About AgentX"], label_visibility="collapsed")
    st.markdown("---")
    st.markdown("<div class='eyebrow'>Run configuration</div>", unsafe_allow_html=True)
    max_results = st.slider("Maximum papers to retrieve", 3, 15, 8)
    if settings.openai_api_key:
        st.markdown(f"<div class='status-pill'>● LLM CONNECTED</div><div style='color:#8291aa;font-size:.72rem;margin-top:7px'>{html.escape(settings.openai_model)}</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div class='status-pill' style='border-color:rgba(155,140,255,.3);background:rgba(155,140,255,.08);color:#b7aaff'>● DEMO MODE</div>", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("<div class='eyebrow'>Agent pipeline</div>", unsafe_allow_html=True)
    for num, name, desc in AGENTS:
        st.markdown(f"<div style='display:flex;gap:10px;align-items:center;margin:13px 0'><span style='font:500 .68rem DM Mono;color:#7d8ba4'>{num}</span><span style='font-weight:700;color:#dbe4f5'>{name}</span></div>", unsafe_allow_html=True)
    st.markdown("<div style='position:fixed;bottom:25px;color:#65738a;font-size:.68rem'>AGENTX MVP · READ-ONLY RESEARCH</div>", unsafe_allow_html=True)

# ---------- Header ----------
if page == "About AgentX":
    st.markdown("<div class='eyebrow'>System overview / 01</div><div class='hero-title'>Research, <span class='gradient-word'>orchestrated.</span></div>", unsafe_allow_html=True)
    st.markdown("<p class='subtle'>AgentX is a research-first multi-agent prototype. It coordinates a sequence of focused agents to plan a literature search, retrieve papers, analyse abstracts, check citation-number traceability and assemble a report.</p>", unsafe_allow_html=True)
    st.markdown("### The five-agent architecture")
    cols = st.columns(5)
    for col, (num, name, desc) in zip(cols, AGENTS):
        with col:
            st.markdown(f"<div class='agent-card'><div class='agent-num'>{num} / AGENT</div><div class='agent-name'>{name}</div><div class='panel-note'>{desc}</div></div>", unsafe_allow_html=True)
    st.markdown("\n<div class='callout'>Important: the current verifier checks citation-number traceability, not whether every scientific claim is true. The MVP uses arXiv metadata and abstracts; it is not a systematic literature review.</div>", unsafe_allow_html=True)
else:
    st.markdown("<div class='eyebrow'>Autonomous research workspace&nbsp;&nbsp; / &nbsp;&nbsp;v0.2</div>", unsafe_allow_html=True)
    st.markdown("<div class='hero-title'>Think deeper.<br><span class='gradient-word'>Research smarter.</span></div>", unsafe_allow_html=True)
    st.markdown("<p class='subtle'>Turn a research question into a structured, source-linked literature brief.<br>Five specialised agents. One coordinated workflow.</p>", unsafe_allow_html=True)

    st.markdown("<div style='height:13px'></div>", unsafe_allow_html=True)
    st.markdown("<div class='panel'><div class='eyebrow'>01 / Define your research objective</div><div style='font-size:1.08rem;font-weight:800;margin:.5rem 0 .25rem'>What do you want to investigate?</div><div class='panel-note' style='margin-bottom:13px'>Be specific. A focused question usually produces more useful literature.</div></div>", unsafe_allow_html=True)
    examples = [
        "How are multi-agent LLM systems evaluated for reliable tool use?",
        "What methods improve factuality and citation reliability in retrieval-augmented generation?",
        "How is explainability evaluated in machine learning systems?",
        "What are the latest approaches to reducing hallucinations in large language models?",
    ]
    chosen = st.selectbox("Start with an example", ["Choose a suggested question…"] + examples, label_visibility="collapsed")
    default_question = st.session_state.agentx_question or ("" if chosen == "Choose a suggested question…" else chosen)
    question = st.text_area("Research question", value=default_question, height=105, placeholder="e.g. Which evaluation methods best measure reliability in autonomous AI agents?", label_visibility="collapsed")
    cta, hint = st.columns([1, 2])
    with cta:
        run_clicked = st.button("✳  Launch research workflow", type="primary", use_container_width=True)
    with hint:
        st.markdown("<div style='padding:12px 0;color:#8291a8;font-size:.76rem'>↳ Searches public arXiv records · Internet connection required</div>", unsafe_allow_html=True)

    if run_clicked:
        if not question.strip():
            st.warning("Enter a research question to begin.")
        else:
            st.session_state.agentx_question = question.strip()
            try:
                with st.spinner("AgentX is coordinating its research agents…"):
                    st.session_state.agentx_result = run_research(question.strip(), max_results)
            except Exception as exc:
                st.session_state.agentx_result = None
                st.error(f"Workflow failed: {type(exc).__name__}: {exc}")

    result = st.session_state.agentx_result
    st.markdown("<div style='height:25px'></div><div class='eyebrow'>02 / Agent orchestration</div><h3 style='margin:.35rem 0 1rem;color:#eaf0ff'>Your research pipeline</h3>", unsafe_allow_html=True)
    agent_cols = st.columns(5)
    for idx, (col, (num, name, desc)) in enumerate(zip(agent_cols, AGENTS)):
        completed = bool(result)
        with col:
            state_class = "done" if completed else "idle"
            state_text = "✓ COMPLETED" if completed else "○ STANDBY"
            st.markdown(f"<div class='agent-card {state_class}'><div class='agent-num'>{num} / MODULE</div><div class='agent-name'>{name}</div><div class='agent-state {' ' if completed else 'wait'}'>{state_text}</div><div class='panel-note' style='margin-top:8px'>{desc}</div></div>", unsafe_allow_html=True)

    if result:
        papers = result.get("papers", [])
        report = result.get("report", "No report generated.")
        st.markdown("<div style='height:25px'></div><div class='eyebrow'>03 / Intelligence output</div><h3 style='margin:.35rem 0 1rem;color:#eaf0ff'>Research briefing</h3>", unsafe_allow_html=True)
        m1, m2, m3, m4 = st.columns(4)
        metrics = [("PAPERS RETRIEVED", str(len(papers)), "arXiv records"), ("AGENTS EXECUTED", "05 / 05", "Sequential pipeline"), ("OPERATING MODE", "LLM" if "LLM" in result.get("mode", "") else "DEMO", result.get("mode", "Configured workflow")), ("SOURCE CHECK", "TRACEABLE", "Citation IDs only")]
        for col, (label, value, note) in zip([m1,m2,m3,m4], metrics):
            with col:
                st.markdown(f"<div class='panel'><div class='panel-kicker'>{label}</div><div class='panel-value'>{value}</div><div class='panel-note'>{html.escape(str(note))}</div></div>", unsafe_allow_html=True)

        st.markdown("<div style='height:18px'></div>", unsafe_allow_html=True)
        tab_overview, tab_sources, tab_analysis, tab_verify, tab_report = st.tabs(["Overview", "Literature sources", "Analysis", "Verification", "Final report"])
        with tab_overview:
            st.markdown("#### Research strategy")
            st.markdown(result.get("plan", "No plan returned."))
            st.markdown("**Search query**")
            st.code(result.get("search_query", ""), language="text")
            if result.get("errors"):
                for err in result["errors"]:
                    st.warning(err)
        with tab_sources:
            st.markdown(f"#### Retrieved literature · {len(papers)} papers")
            if not papers:
                st.info("No papers were retrieved. Try a broader query or check your internet connection.")
            for i, paper in enumerate(papers, 1):
                title = html.escape(paper.get("title", "Untitled paper"))
                authors = html.escape(", ".join(paper.get("authors", [])[:4]))
                published = html.escape(str(paper.get("published", "Date unknown")))
                url = html.escape(paper.get("url", ""), quote=True)
                abstract = html.escape(paper.get("abstract", ""))
                st.markdown(f"<div class='source-card'><div class='panel-kicker'>SOURCE {i:02d} · {published}</div><div class='source-title'>{title}</div><div class='source-meta'>{authors}</div><div style='color:#aab7ca;font-size:.84rem;line-height:1.65;margin:.6rem 0'>{abstract}</div><a class='source-link' href='{url}' target='_blank'>↗ Open original paper</a></div>", unsafe_allow_html=True)
        with tab_analysis:
            st.markdown(result.get("analysis", "No analysis returned."))
        with tab_verify:
            st.markdown(result.get("verification", "No verification returned."))
            st.markdown("<div class='callout'>Verification scope: this MVP checks whether referenced citation numbers map to retrieved records. It does not independently validate factual claims, methods or reported results.</div>", unsafe_allow_html=True)
        with tab_report:
            st.markdown(result.get("report", "No report generated."))
            st.download_button("↓  Download research report", report, "agentx_research_report.md", "text/markdown", use_container_width=True)
        st.markdown("<div style='height:14px'></div><div class='callout'>Academic use note: treat this as a preliminary research aid. Open the original papers and verify claims against their full text before citing them.</div>", unsafe_allow_html=True)
    else:
        st.markdown("<div style='margin-top:22px;padding:20px 22px;border:1px dashed rgba(145,162,195,.23);border-radius:16px;background:rgba(15,22,34,.5)'><div class='panel-kicker'>Awaiting research input</div><div style='color:#c7d1e2;font-weight:700;margin:.4rem 0'>Your research workspace is ready.</div><div style='color:#8291a8;font-size:.83rem'>Launch a workflow to populate the agent pipeline, source library, analysis and final report.</div></div>", unsafe_allow_html=True)
