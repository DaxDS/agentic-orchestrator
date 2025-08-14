# Agentic Orchestrator (Python) â€” LLMâ€‘assisted Planner  [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)  [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A compact agentic framework: the **Planner** asks your OpenAI model to produce up to 5 ordered tasks; the **Orchestrator** routes them to specialized **Agents**; outputs are logged for traceability.

## Reliability hardening
- **Strict planning vocabulary:** `research:`, `analyze`, `compare`, `summarize`, `verdict`.
- **Robust routing:** nearâ€‘synonyms like `final`, `finalize`, `combine` autoâ€‘route to **Summarizer**.
- **Wikipedia fallback:** long/phrased queries get autoâ€‘shortened to avoid 404s.
- **Offline tests:** set `OFFLINE_WIKI=1` and `OFFLINE_SUMMARY=1` to run without network.

## Agents included
- **WebResearcher** (`research:`): quick facts via Wikipedia REST.
- **Analyzer** (`analyze`): pulls factors, strengths/weaknesses from notes.
- **Comparator** (`compare`): structured comparison with criteria.
- **Summarizer** (`summarize`): concise synthesis; can force a oneâ€‘name verdict when asked.
- **Verdict** (`verdict`/`decide`): picks **exactly one** winner with 2â€“3 justifications.

## Requirements
- Python 3.10+
- OpenAI API key

## Setup
```bash
python -m venv .venv
# Windows: .venv\Scripts\activate  [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)  [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env  # then edit with your key
