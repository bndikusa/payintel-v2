\# PayIntel v2: Agentic AI Payment Intelligence Platform



An AI system that helps small businesses get paid faster. It reads invoice

emails, matches messy bank payments to the right invoice, flags risky

payments, sends anything uncertain to a human, and answers questions like

"who still owes me?"



Version 2 builds on \[version 1](https://github.com/bndikusa/payintel) and turns

separate scripts into one connected system.



\## How it works



Invoice email -> Intake agent (Gemini) -> Matching agent (ChromaDB)

\-> Risk agent -> Guardrail -> SQLite -> FastAPI / Dashboard / Q\&A



| Part | File | What it does |

|---|---|---|

| Intake agent | `pipeline3.py` | Gemini reads a plain-English invoice email and returns structured JSON |

| Vector database | `vector\_match.py` | Stores invoices in ChromaDB and finds the closest match for each payment |

| Risk agent | `pipeline3.py` | Flags amount mismatches and payments over $800 |

| Guardrail | `pipeline3.py` | Weak matches (distance > 1.0) and risks go to a human |

| Orchestration | `pipeline3.py` | LangGraph runs intake -> matching -> risk -> guardrail |

| Storage | `pipeline4.py` | Saves every result to SQLite (`payintel.db`) |

| API | `api.py` | FastAPI service: `/matches`, `/review`, and `/match` for new payments |

| RAG Q\&A | `ask.py` | Ask "Who still owes me?" and Gemini answers only from saved records |

| Dashboard | `dashboard.py` | Streamlit page with counts, review list and match-strength chart |



Earlier files (`match1-3.py`, `risk.py`, `pipeline.py`, `pipeline2.py`,

`evaluate.py`, `intake.py`) show how the project was built step by step.



\## Responsible AI

\- \*\*Human in the loop:\*\* nothing risky or uncertain is auto-approved

\- \*\*Grounding:\*\* the Q\&A tool answers only from stored records and says "I don't know" otherwise

\- \*\*Evaluation:\*\* `evaluate.py` measures matching accuracy against an answer key

\- \*\*No secrets in code:\*\* the API key is read from an environment variable



\## Tech stack

Python 3.12, LangGraph, Google Gemini, ChromaDB, sentence-transformers,

SQLite, FastAPI, Streamlit, pandas



\## Run it

1\. `py -3.12 -m venv venv312` and activate it

2\. `pip install pandas numpy sentence-transformers langgraph google-genai chromadb fastapi uvicorn streamlit`

3\. `$env:GEMINI\_API\_KEY = "your-key"`

4\. `python pipeline4.py` to process payments and save results

5\. `uvicorn api:app --reload`, then open http://127.0.0.1:8000/docs

6\. `streamlit run dashboard.py` for the dashboard

7\. `python ask.py` to ask questions



\## What I'd add next

Real bank data feeds, an LLM-based risk agent, cost and drift monitoring over

time, and deployment to the cloud.



All data in this project is fake test data.

