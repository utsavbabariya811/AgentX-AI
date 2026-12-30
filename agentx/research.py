from __future__ import annotations
import time
import requests
import xml.etree.ElementTree as ET
from typing import Any

ARXIV_API = "https://export.arxiv.org/api/query"
ATOM = "{http://www.w3.org/2005/Atom}"
ARXIV = "{http://arxiv.org/schemas/atom}"

def search_arxiv(query: str, max_results: int = 8) -> list[dict[str, Any]]:
    params = {
        "search_query": f"all:{query}",
        "start": 0,
        "max_results": max(1, min(int(max_results), 20)),
        "sortBy": "relevance",
        "sortOrder": "descending",
    }
    headers = {"User-Agent": "AgentX-Student-Research-Project/0.1 (educational use)"}
    response = requests.get(ARXIV_API, params=params, headers=headers, timeout=30)
    response.raise_for_status()
    root = ET.fromstring(response.text)
    papers: list[dict[str, Any]] = []
    for entry in root.findall(f"{ATOM}entry"):
        title = " ".join((entry.findtext(f"{ATOM}title") or "").split())
        abstract = " ".join((entry.findtext(f"{ATOM}summary") or "").split())
        paper_id = (entry.findtext(f"{ATOM}id") or "").strip()
        published = (entry.findtext(f"{ATOM}published") or "")[:10]
        authors = [a.findtext(f"{ATOM}name") or "" for a in entry.findall(f"{ATOM}author")]
        categories = [c.attrib.get("term", "") for c in entry.findall(f"{ARXIV}primary_category")]
        if title and paper_id:
            papers.append({
                "title": title, "abstract": abstract, "url": paper_id,
                "published": published, "authors": authors[:8], "categories": categories
            })
    time.sleep(0.4)
    return papers

def format_papers(papers: list[dict], limit: int = 8) -> str:
    chunks = []
    for idx, paper in enumerate(papers[:limit], start=1):
        authors = ", ".join(paper.get("authors", [])[:4]) or "Authors not listed"
        if len(paper.get("authors", [])) > 4:
            authors += ", et al."
        chunks.append(
            f"[{idx}] {paper['title']}\nAuthors: {authors}\n"
            f"Published: {paper.get('published', 'Unknown')}\n"
            f"URL: {paper['url']}\nAbstract: {paper.get('abstract', '')}"
        )
    return "\n\n".join(chunks)
