# AgentX — Autonomous Research & Problem-Solving System

AgentX is a research-first multi-agent AI application. It accepts a research question, creates a plan, searches arXiv, analyses paper abstracts, checks source metadata, and produces a cited Markdown report.

This is a working MVP foundation, not a finished autonomous general-purpose agent. It deliberately starts with read-only academic research.

## Features
- Streamlit user interface
- LangGraph workflow: Planner, Researcher, Analyst, Verifier, Reporter
- arXiv discovery using its public API
- Optional LLM support through an OpenAI-compatible API
- Deterministic fallback mode without an API key
- Source links and metadata in generated reports

## Requirements
- Python 3.10+
- Internet access for arXiv search
- Optional API key for an OpenAI-compatible chat model

## Windows setup
```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```
If PowerShell blocks activation, use `.\.venv\Scripts\activate.bat`.

Copy `.env.example` to `.env`, optionally configure an LLM, then run:
```powershell
streamlit run app.py
```
Open `http://localhost:8501`.

## Optional LLM configuration
```env
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-4o-mini
OPENAI_BASE_URL=
```
Leave the key blank for demo mode. Never commit `.env` or expose API keys.

## Workflow
1. Planner creates a search plan.
2. Researcher searches arXiv.
3. Analyst compares retrieved metadata and abstracts.
4. Verifier checks citation traceability and flags limitations.
5. Reporter creates the final report.

LangGraph controls the workflow state. The MVP uses a fixed, inspectable sequence; iterative replanning is a future enhancement.

## Research contribution
Test whether verification-guided multi-agent research improves reliability over a single-agent baseline. Compare:
- Single LLM baseline
- Multi-agent workflow without verification
- Multi-agent workflow with verification

Suggested metrics: Precision@K, Recall@K, citation validity, unsupported-claim rate (human annotation), task completeness, latency and API cost. Use a manually checked benchmark and report limitations honestly.

## Limitations
- arXiv is not a complete scholarly index.
- The MVP analyses abstracts, not full papers.
- Citation checks confirm traceability, not scientific truth.
- PDF ingestion, OpenAlex/Crossref, persistent memory, authentication and production deployment are not included yet.
- API calls may cost money depending on provider.

## Safety
This version is read-only. Do not add arbitrary code execution or external actions without sandboxing, explicit approval and strict permissions.
