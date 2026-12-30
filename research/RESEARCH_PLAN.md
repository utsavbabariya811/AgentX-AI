# AgentX Research Plan

## Proposed research question
Does a verification-guided multi-agent architecture improve research-task reliability compared with a single-agent LLM baseline?

## Hypotheses
- H1: A verifier can reduce invalid or unsupported citations.
- H2: Multi-agent decomposition may improve task completeness on multi-step questions.
- H3: Verification may increase latency and API cost.

These are hypotheses to test, not claims.

## Experimental conditions
A. Single-agent baseline  
B. Multi-agent workflow without verifier  
C. Multi-agent workflow with verifier  
D. Multi-agent workflow with verifier and replanning (future version)

## Metrics
- Precision@5 and Recall@5 for retrieved papers
- Citation validity rate
- Unsupported-claim rate (human annotation)
- Task completeness (rubric-based)
- Latency
- Estimated API cost

## Reproducibility
Create 20–50 research questions with manually curated reference papers. Record query, date, model, prompt version, retrieved papers, output, latency and cost. Repeat stochastic runs where possible.

## Limitations and ethics
arXiv is incomplete. Do not present generated gaps as established facts. Review full texts before citing. Respect publisher licensing and dataset terms.
