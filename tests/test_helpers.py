from agentx.workflow import _fallback_plan
from agentx.research import format_papers

def test_fallback_plan_returns_query_and_plan():
    query, plan = _fallback_plan("How do AI agents plan and use tools?")
    assert "AI" in query
    assert "Search arXiv" in plan

def test_format_papers_includes_citation_and_url():
    papers = [{
        "title": "A Test Paper", "authors": ["A. Author"],
        "published": "2025-01-01", "url": "https://arxiv.org/abs/2501.00001",
        "abstract": "A short abstract."
    }]
    formatted = format_papers(papers)
    assert "[1] A Test Paper" in formatted
    assert "https://arxiv.org/abs/2501.00001" in formatted
