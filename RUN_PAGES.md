# RUN_PAGES — Run the AegisCare pages & services

This single guide replaces project Markdown files. It explains how to run the dashboard, REST API, and the Pathway vector indexing server locally (Windows / PowerShell examples).

Prerequisites
- Python 3.9+ and a virtual environment
- Install dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Configure environment variables
- Create a `.env` file in the project root with at least:

```text
OPENAI_API_KEY=sk-...
# Optional: HUGGING_FACE_TOKEN, MISTRAL_API_KEY
PATHWAY_HOST=localhost
PATHWAY_PORT=8765
```

1) Start the Pathway / Vector store (semantic index)
- This process ingests CSVs and exposes a vector retrieval endpoint (default localhost:8765).

```powershell
# from project root
python -m pathway.realtime_index
# or if your vector server is under pathway-backend use that entrypoint
# python pathway-backend/realtime_rag_indexer.py
```

Watch the output for a ready message (server listening on port 8765).

2) Start the REST API (FastAPI)

```powershell
python -m api.main
# open http://localhost:8000/docs to inspect endpoints
```

3) Start the Streamlit dashboard (UI)

```powershell
streamlit run ui/dashboard.py
# open the URL Streamlit reports (typically http://localhost:8501)
```

4) Run the interactive demo (optional)

```powershell
python demo.py
```

Notes & troubleshooting
- If the vector store is unavailable the agent falls back to rule-based decisions only.
- If LLM keys are missing, demo will use fallback behaviour; set `OPENAI_API_KEY` to enable full RAG+LLM.
- Ports: Pathway vector store (8765), FastAPI (8000), Streamlit (8501 default). Ensure they are free.

Quick health checks
- Vector store: `curl http://localhost:8765/` (or check its console)
- API: visit `http://localhost:8000/health` or `http://localhost:8000/docs`

Advanced
- To run components via Docker or Kubernetes, create a container for each service and expose the same ports.

Contact
- For local issues inspect logs printed by each process in its terminal.
