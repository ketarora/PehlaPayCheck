# PehlaPaycheck

First-salary tax clarity for India — exact numbers from a deterministic engine, explanations grounded in IT Act sections.

## Architecture

```
User → Next.js UI → FastAPI
                      ├── Tax Engine (pure Python, pytest-verified)
                      └── RAG Layer (retrieval + optional OpenAI synthesis)
```

**Critical boundary:** The LLM never computes tax. All arithmetic lives in `app/tax_engine/`.

## Quick start

### Backend

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Works without PostgreSQL — calculations persist in-memory. For full persistence:

```bash
docker compose up -d
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

### Tests

```bash
pytest -v
```

## API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Service status |
| POST | `/v1/calculate` | Old vs New regime comparison |
| POST | `/v1/explain` | Grounded Q&A with citations |

## Evaluation (FY 2025-26)

| Suite | Scenarios | Status |
|-------|-----------|--------|
| Old regime unit tests | 13 | Pass |
| HRA exemption tests | 6 | Pass |
| New regime + comparison | 5 | Pass |
| Evaluation scenarios | 5 | Pass |
| API integration | 2 | Pass |

**31 automated scenarios** — old regime cross-checked against published TOI walkthrough; HRA against Section 10(13A)/Rule 2A.

## Optional: OpenAI

Set `OPENAI_API_KEY` in `.env` for richer `/v1/explain` synthesis. Without it, answers are composed deterministically from retrieved knowledge chunks.

## Project structure

```
app/
  tax_engine/     # Deterministic calculation core
  rag/            # Knowledge base + retrieval + composer
  api/            # FastAPI routes
  services/       # Orchestration
frontend/         # Next.js guided UI
tests/            # Unit, evaluation, API tests
```

## Resume bullets (fill after your own verification)

- Built hybrid tax-clarity engine: deterministic Python core + RAG explanation layer via pgvector-ready schema.
- Verified calculation correctness against 31 automated scenarios spanning slabs, HRA, 80C/80D, and regime comparison.
- Enforced strict separation between computation and LLM explanation — financial advice without hallucinated numbers.
