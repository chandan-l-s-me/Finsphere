# FinSphere 2.0

Personal finance analysis and recommendation platform (backend + modern React frontend).

## Project summary

FinSphere 2.0 ingests users' transaction data (CSV or PDFs), runs a pipeline of agents to analyze finances, produces AI-enhanced insights, computes a FairScore-like credit metric, and offers investment recommendations. The project contains a Python FastAPI backend and a React/Vite frontend.

## Video Demo

[![Watch the video](https://img.youtube.com/vi/87VcoyG8Ngo/maxresdefault.jpg)](https://youtu.be/87VcoyG8Ngo)

## High-level features

- Upload CSV / PDF transaction files
- Automated transaction extraction (PDF parsing)
- Rule-based and AI-powered categorization (Gemini / Google generative AI)
- Financial metrics: income, expenses, net savings, monthly summaries
- AI-generated insights and investment recommendations
- Exportable PDF report (via wkhtmltopdf / pdfkit)
- Simple in-memory store for agent outputs (MemoryManager). Swap to Redis/Postgres in production.

## Tech stack

- Backend
  - Python 3.x
  - FastAPI (web framework)
  - Uvicorn (ASGI server)
  - pandas (data processing)
  - pdfplumber (PDF text extraction)
  - pdfkit + wkhtmltopdf (PDF report generation)
  - Jinja2 (HTML templating for reports)
  - python-dotenv (load .env)
  - google-generativeai (optional; Gemini model used when GEMINI_API_KEY provided)
  - python-multipart (file uploads)

- Frontend
  - React 18 (UI)
  - Vite (dev server / bundler)
  - Tailwind CSS (styling)
  - Recharts / Chart.js (charts)
  - Axios (HTTP requests)
  - react-router-dom (routing)

- Developer / tooling
  - Node.js & npm (frontend dev/build)
  - pip (Python deps)
  - wkhtmltopdf (native binary—required for PDF report generation)

## Project structure (important files/folders)

- FINSPHERE/  — Backend
  - main.py — FastAPI app and endpoints (upload, analyze, insights, credit-score, dashboard, download-report)
  - requirements.txt — Python dependencies
  - agents/ — orchestration + agents
    - orchestrator.py — coordinates agents pipeline
    - memory_manager.py — in-memory storage for agent outputs
    - analysis_agent.py — calculates metrics and optionally calls Gemini for categorization
    - insights_agent.py, credit_agent.py, investment_advisor_agent.py — other agents used by orchestrator

- frontendzip/frontend/ — Frontend app (React + Vite + Tailwind)
  - package.json — frontend dependencies and scripts (`dev`, `build`, `preview`)
  - src/ — React source files and components

## Environment & prerequisites

- Python 3.10+ recommended
- Node.js (16+) and npm for frontend
- wkhtmltopdf installed and available on the host system for PDF export (pdfkit requires this binary). On Windows, update the path in `main.py` or ensure `wkhtmltopdf` is in PATH.

Environment variables (create a `.env` file in `backend/`):

- `GEMINI_API_KEY` — Optional. If set, the backend will try to use Google Generative AI (Gemini) for intelligent expense categorization. If omitted, rule-based categorization is used.

Other notes:
- `main.py` uses `python-dotenv` to load environment variables.

## Backend — Install & run

1. Open a terminal and change to the backend folder:

```cmd
cd backend
```

2. (Optional) Create and activate a virtual environment (Windows cmd):

```cmd
python -m venv .venv
.\.venv\Scripts\activate
```

3. Install Python dependencies:

```cmd
pip install -r requirements.txt
```

4. Create a `.env` file and (optionally) add your `GEMINI_API_KEY`

5. Make sure wkhtmltopdf is installed. On Windows, update the `pdf_path` variable in `backend/main.py` or add wkhtmltopdf to PATH.

6. Start the backend (development):

```cmd
python main.py
```

Or run with uvicorn directly (reload enabled):

```cmd
uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

API endpoints (selected):
- `GET /` — health/message
- `POST /upload` — upload CSV or PDF with transactions
- `POST /analyze` — run agent pipeline (requires uploaded data)
- `GET /insights` — fetch generated insights
- `GET /credit-score` — fetch FairScore result
- `GET /investment-recommendations` — fetch investment suggestions
- `GET /dashboard` — aggregated results
- `GET /download-report` — download generated PDF report

## Frontend — Install & run

1. Change to the frontend folder:

```cmd
cd frontend
```

2. Install dependencies:

```cmd
npm install
```

3. Run the dev server (Vite):

```cmd
npm run dev
```

By default Vite dev server often runs on port 5173. The backend CORS in `main.py` allows `http://localhost:3000` and `http://localhost:5173`.

## Notes on AI usage

- The project optionally integrates with Google Generative AI (Gemini) via the `google-generativeai` package. The `AnalysisAgent` tries to initialize Gemini when `GEMINI_API_KEY` is present. If the initialization fails or the key is not set, a robust rule-based fallback categorizer is used.

## Testing / common workflows

1. Start the backend (see above).
2. Start the frontend and open the app in the browser.
3. Upload a sample CSV or PDF with transaction lines.
4. Click analyze to run the pipeline. Fetch insights or download the report.

## Production considerations / next steps

- Replace `MemoryManager` with a persistent store (Redis, Postgres) for multi-user support.
- Secure environment variables and never commit API keys.
- Add authentication (JWT / OAuth) for user data isolation.
- Add unit tests for agents and CI pipeline.

## Contributing

1. Fork the repo and create a branch for your change.
2. Add tests for new features where applicable.
3. Open a pull request with a clear description and any manual test steps.

## License

Specify a license for the project (not included in this repo). Add a `LICENSE` file as needed.

---

If you'd like, I can:
- add `README.md` to the root of `FINSPHERE/` instead of workspace root,
- add example `.env.example` with placeholders (GEMINI_API_KEY),
- add a short Postman collection or curl examples for the API endpoints.
 
Tell me which extras you'd like and I will add them.
