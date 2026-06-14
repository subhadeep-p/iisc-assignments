# MP4 — AI-Powered Airline Customer Support System

IISc / TalentSprint — Advanced Certification Programme in Agentic & Generative AI, **Mini-Project 4**.

An AI customer-support assistant that answers passenger queries by routing them through an
intent classifier to one of three paths — a **SQL agent** over real flight data (PostgreSQL/Supabase),
a **RAG** pipeline over an airline FAQ knowledge base (Pinecone), or a polite **fallback** —
all wrapped in input/output **guardrails**, exposed as a **FastAPI** service, and driven by a
**Streamlit** UI. (Part A = core pipeline, Part B = guardrails, evaluation, API, UI.)

## Architecture

```
                      ┌─────────────────┐
   user query ──▶ Input Guardrail ──▶ Classifier (LLM)
                      └─────────────────┘        │
                 ┌───────────────┬───────────────┴───────────────┐
              Need SQL        Non SQL                       Out of Context
                 │               │                                │
          SQL gen + ReAct   RAG (Pinecone +                 Fallback LLM
          agent on Postgres  HF embeddings)                  chain
                 └───────────────┴───────────────┬───────────────┘
                                          Output Guardrail ──▶ response
```

| Component        | Tech                                                              |
|------------------|-------------------------------------------------------------------|
| LLM              | Groq `openai/gpt-oss-120b` (OpenAI-compatible) via LangChain       |
| Classifier       | LLM chain → `Need SQL` / `Non SQL` / `Out of Context`             |
| SQL path         | LLM SQL generation + LangGraph ReAct agent, read-only Supabase PG |
| RAG path         | Pinecone `airline-faq-index` + `all-MiniLM-L6-v2` embeddings      |
| Guardrails       | regex input/output filters (prompt-injection, secrets, unsafe SQL)|
| API              | FastAPI — `POST /query`                                            |
| UI               | Streamlit chat interface                                          |

## Files

| File              | Purpose                                                     |
|-------------------|-------------------------------------------------------------|
| `pipeline.py`     | Full Part-A pipeline + Part-B guardrails (`guarded_airline_pipeline`) |
| `app.py`          | FastAPI app exposing `POST /query`                          |
| `ui.py`           | Streamlit chat UI (calls the API)                          |
| `evaluate.py`     | Part-B evaluation harness (routing accuracy + breakdown)   |
| `requirements.txt`| Python dependencies                                        |
| `.env.example`    | Required environment variables                             |
| `run.sh`          | Launches FastAPI + Streamlit                               |

## Run it in GitHub Codespaces

```bash
cd MP4-airline-support

# 1. Install deps (CPU-only torch first to skip the giant CUDA wheel)
pip install torch --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt

# 2. Configure secrets
cp .env.example .env
#   ...edit .env and fill in GROQ_API_KEY, PINECONE_API_KEY, PG_* ...

# 3. Launch backend + UI
bash run.sh
```

- **FastAPI** → port **8000** (`/docs` for Swagger, `POST /query`)
- **Streamlit UI** → port **8501** (open the forwarded URL from the Codespaces *Ports* tab)

Test the API directly:

```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"query":"What is the status of flight 6E477 on 10 Nov 2026?"}'
```

Run the evaluation:

```bash
python evaluate.py
```

## Notes

- Secrets live only in `.env` (git-ignored). For Codespace rebuilds, add them as
  **Codespaces secrets** (repo Settings → Secrets and variables → Codespaces) so they are
  injected automatically.
- The Pinecone index `airline-faq-index` is reused if it already exists; otherwise
  `pipeline.py` rebuilds it from the FAQ PDF on first import.
