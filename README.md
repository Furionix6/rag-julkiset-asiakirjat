# rag-julkiset-asiakirjat

A retrieval-augmented generation (RAG) assistant that answers questions about **Finnish public-sector documents**
(municipal decisions, legislation) and always cites the passages it used. Built like production software:
tests and evaluations as code, CI, containers.

> Status: work in progress. See the milestones below.

## Why this project

Public organisations publish thousands of decisions and regulations, but finding the right paragraph is slow.
This assistant retrieves the relevant passages and answers in Finnish with sources, and says "I don't know" when the
documents do not contain the answer. The interesting part is not the prompt but making it **measurable and reliable**:
an evaluation suite runs in CI, so every change shows whether retrieval and answers got better or worse.

## Architecture (milestone 1)

```
data/raw/*.pdf|txt|md ──► ingest: read → chunk (overlap) → embed ──► index/ (vectors.npy + chunks.json)
question ──► embed ──► cosine search top-k ──► prompt with numbered passages ──► LLM ──► answer + sources
                                                                   FastAPI: POST /ask, GET /health
evals/questions.jsonl ──► run_evals.py ──► retrieval hit rate + answer checks ──► fails CI below threshold
```

The first version deliberately uses a plain NumPy index so every step is visible. Later milestones swap in a real
vector database and an agent.

## Getting started

Requires Python 3.11+ and an OpenAI-compatible API key (OpenAI, or Azure OpenAI through its v1 endpoint:
set `OPENAI_BASE_URL=https://<resource>.openai.azure.com/openai/v1/` and use your deployment names as model names).

```bash
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: source .venv/bin/activate
pip install -e ".[dev]"
copy .env.example .env            # then fill in the key and model names
pytest                            # unit tests, no API key needed
rag-download-helsinki --urls data/helsinki-kaupunginhallitus.txt  # 40 public City of Helsinki decisions
rag-ingest data/raw               # build the index from your documents
uvicorn rag_docs.api:app --reload # http://127.0.0.1:8000/docs
python evals/run_evals.py         # needs the index and an API key
```

Docker:

```bash
docker build -t rag-docs .
docker run --env-file .env -v ${PWD}/index:/app/index -p 8000:8000 rag-docs
```

## Milestones

- [ ] **M1 Baseline:** ingest 20–50 public documents, `/ask` answers with sources, unit tests green in CI
- [ ] **M2 Evals as code:** 30+ questions with expected sources; retrieval hit rate and answer checks run in CI on
      demand; add an LLM-as-judge faithfulness check (e.g. Ragas or DeepEval)
- [ ] **M3 Better retrieval:** chunk size experiments, hybrid search (BM25 + vectors), re-ranking; record the eval
      results of each experiment in `evals/results.md`
- [ ] **M4 Vector database:** move the index to pgvector or Azure AI Search
- [ ] **M5 Agent:** LangGraph agent that decides between search, a metadata filter (date, municipality) and asking a
      clarifying question; expose the search as an **MCP server** tool. Document when the agent is *not* worth it
- [ ] **M6 Production concerns:** tracing/observability (e.g. Langfuse), prompt-injection tests, output guardrails,
      a short note on the EU AI Act risk class of this use case
- [ ] **M7 Deploy:** container to Azure Container Apps (or similar) from CI

## Data

See [data/README.md](data/README.md). Currently 40 public decisions of the City of Helsinki City Board
(paatokset.hel.fi), downloaded by `rag-download-helsinki`.

## Project layout

```
src/rag_docs/   config, chunking, ingest (CLI), embeddings, store (vector index), answer, api (FastAPI)
  sources/      download scripts for public sources (helsinki: paatokset.hel.fi)
tests/          unit tests (no network)
evals/          evaluation questions and runner
data/           download lists; documents go to data/raw/ (not committed)
```
