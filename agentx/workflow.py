from __future__ import annotations
from typing import TypedDict, Any
import re
from langgraph.graph import StateGraph, END
from agentx.llm import ask_llm
from agentx.prompts import PLANNER_PROMPT, ANALYST_PROMPT, VERIFIER_PROMPT, REPORT_PROMPT
from agentx.research import search_arxiv, format_papers

class AgentState(TypedDict, total=False):
    question: str
    max_results: int
    search_query: str
    plan: str
    papers: list[dict[str, Any]]
    analysis: str
    verification: str
    report: str
    errors: list[str]
    mode: str

def _fallback_plan(question: str) -> tuple[str, str]:
    query = " ".join(question.strip().split()[:10])
    plan = (
        "1. Search arXiv for papers related to the question.\n"
        "2. Identify recurring methods and research themes.\n"
        "3. Compare retrieved abstracts and publication dates.\n"
        "4. Identify preliminary gaps requiring full-text review.\n"
        "5. Check citation IDs and prepare a source-linked report."
    )
    return query, plan

def planner_node(state: AgentState) -> AgentState:
    question = state["question"]
    answer = ask_llm(PLANNER_PROMPT.format(question=question))
    if answer:
        lines = [line.strip() for line in answer.splitlines() if line.strip()]
        query = lines[0].split(":", 1)[-1].strip()[:180] if lines else question
        return {"plan": answer, "search_query": query, "mode": "LLM-assisted"}
    query, plan = _fallback_plan(question)
    return {"plan": plan, "search_query": query, "mode": "Demo mode (no LLM API key)"}

def researcher_node(state: AgentState) -> AgentState:
    try:
        papers = search_arxiv(state.get("search_query") or state["question"], state.get("max_results", 8))
        return {"papers": papers}
    except Exception as exc:
        return {"papers": [], "errors": [f"arXiv search failed: {type(exc).__name__}: {exc}"]}

def analyst_node(state: AgentState) -> AgentState:
    papers = state.get("papers", [])
    if not papers:
        return {"analysis": "No papers were retrieved. Check internet access or try a broader research question."}
    records = format_papers(papers)
    answer = ask_llm(ANALYST_PROMPT.format(question=state["question"], papers=records))
    if answer:
        return {"analysis": answer}
    titles = "\n".join(f"- [{i}] {p['title']} ({p.get('published', 'date unknown')})" for i, p in enumerate(papers, 1))
    corpus = " ".join(p.get("abstract", "").lower() for p in papers)
    terms = ["large language model", "agent", "retrieval", "reasoning", "planning", "evaluation", "benchmark", "tool"]
    themes = [term for term in terms if term in corpus]
    return {"analysis": (
        "## Retrieved literature\n" + titles +
        "\n\n## Preliminary themes\n" + (", ".join(themes) if themes else "No dominant keyword theme detected automatically.") +
        "\n\n## Evidence limitations\nDemo-mode analysis uses titles and abstracts only. "
        "It does not establish comparative performance or prove research gaps. Review full papers."
    )}

def verifier_node(state: AgentState) -> AgentState:
    papers = state.get("papers", [])
    draft = state.get("analysis", "")
    if not papers:
        return {"verification": "Verification not completed because no source papers were retrieved."}
    answer = ask_llm(VERIFIER_PROMPT.format(
        question=state["question"], papers=format_papers(papers), draft=draft
    ))
    if answer:
        return {"verification": answer}
    used = {int(x) for x in re.findall(r"\[(\d+)\]", draft)}
    valid = set(range(1, len(papers) + 1))
    invalid = sorted(used - valid)
    return {"verification": (
        f"Metadata check: {len(papers)} retrieved paper record(s). "
        f"Invalid citation IDs: {invalid if invalid else 'none'}. "
        "This checks citation-number traceability only; it does not verify scientific claims."
    )}

def reporter_node(state: AgentState) -> AgentState:
    papers = state.get("papers", [])
    answer = ask_llm(REPORT_PROMPT.format(
        question=state["question"], analysis=state.get("analysis", ""),
        verification=state.get("verification", "")
    ))
    body = answer or (
        f"# AgentX Research Report\n\n**Research question:** {state['question']}\n\n"
        f"{state.get('analysis', '')}\n\n## Verification notes\n{state.get('verification', '')}"
    )
    refs = "\n\n## Retrieved sources\n"
    for i, p in enumerate(papers, 1):
        authors = ", ".join(p.get("authors", [])[:4])
        refs += f"\n{i}. **{p['title']}** — {authors} ({p.get('published', 'date unknown')}). [arXiv]({p['url']})"
    note = (
        "\n\n---\n**Method note:** AgentX searched arXiv and used returned metadata and abstracts. "
        "This is a preliminary research aid, not a systematic review. Verify claims against full texts."
    )
    errors = state.get("errors", [])
    if errors:
        note += "\n\n**Warnings:** " + "; ".join(errors)
    return {"report": body + refs + note}

def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("planner", planner_node)
    graph.add_node("researcher", researcher_node)
    graph.add_node("analyst", analyst_node)
    graph.add_node("verifier", verifier_node)
    graph.add_node("reporter", reporter_node)
    graph.set_entry_point("planner")
    graph.add_edge("planner", "researcher")
    graph.add_edge("researcher", "analyst")
    graph.add_edge("analyst", "verifier")
    graph.add_edge("verifier", "reporter")
    graph.add_edge("reporter", END)
    return graph.compile()

def run_research(question: str, max_results: int = 8) -> AgentState:
    if not question or not question.strip():
        raise ValueError("Please enter a research question.")
    return build_graph().invoke({
        "question": question.strip(), "max_results": max_results, "errors": []
    })
