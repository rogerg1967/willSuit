# AI-Powered Document Analyzer

## Project Overview

Full-stack application for analyzing PDF documents using Anthropic Claude Sonnet. Users train the AI with example documents and reference Q&A pairs, validate performance with test documents, then analyze new documents to extract structured question-answer pairs.

## Architecture

- **Backend**: FastAPI (Python 3.10+), async throughout, port 8000
- **Frontend**: Vue 3 (Composition API) + Vite + Tailwind CSS, port 5173 (dev)
- **Database**: PostgreSQL via SQLAlchemy (async) + Alembic migrations
- **AI**: Anthropic Claude API with Files API and ephemeral message caching

## Project Structure

```
ai_powered_document_analyzer/
├── backend/
│   ├── app/
│   │   ├── config/          # database.py (async PG), settings.py (Pydantic)
│   │   ├── models/          # database.py (SQLAlchemy ORM), analysis.py & document.py (Pydantic)
│   │   ├── routes/          # documents.py (training/validation), analysis.py, chat.py
│   │   ├── services/        # document_analyzer.py, anthropic_service.py, pdf_encoder.py, database_service.py
│   │   ├── utils/           # context_logger.py, file_manager.py
│   │   ├── static/          # Built frontend assets (served in production)
│   │   ├── dependencies.py  # Shared dependency injection
│   │   └── main.py          # FastAPI app entry point
│   ├── alembic/             # Database migrations
│   ├── .env                 # Environment config (not committed)
│   ├── .env.example         # Template for .env
│   ├── pyproject.toml       # Python dependencies
│   └── requirements.txt     # Pip requirements
├── frontend/
│   ├── src/
│   │   ├── components/      # Reusable: DocumentUpload, AnswerEditor, LoadingSpinner, etc.
│   │   ├── views/           # TrainingView, ValidationView, AnalysisView, ChatView
│   │   ├── stores/          # Pinia: documentStore.js, analysisStore.js
│   │   ├── services/        # api.js (Axios client)
│   │   ├── router/          # Vue Router config
│   │   ├── App.vue          # Root component with navigation
│   │   └── main.js          # Frontend entry point
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
└── Document_analyzer_test_data/  # Sample invoice PDFs for testing
```

## Key Entry Points

- Backend server: `backend/app/main.py` — run with `uvicorn app.main:app --reload`
- Frontend dev: `frontend/` — run with `npm run dev`
- Database setup: `backend/setup_database.py`
- Migrations: `backend/alembic/`

## Database Models (backend/app/models/database.py)

- **FileMetadata** — file info + Anthropic Files API references
- **TrainingSession** — training workflow state, links to sample/reference/template files
- **ChatContext** — conversation contexts with JSON data
- **ConversationMessage** — individual messages with role/content/sequence
- **TestValidationSession** — test results, accuracy scores, approval status
- **TestQuestion** / **FeedbackEntry** — per-question test results and feedback history

All models use UUID public keys and created_at/updated_at timestamps.

## API Routes

Base URL: `http://localhost:8000`

| Prefix | File | Purpose |
|---|---|---|
| `/api/training/` | routes/documents.py | Upload docs, process training, test validation, feedback |
| `/api/analysis/` | routes/analysis.py | Upload, analyze, correct answers, export results |
| `/api/chat/` | routes/chat.py | Retrieve chat contexts and message history |
| `/health`, `/info` | main.py | Health check and API info |
| `/docs`, `/redoc` | main.py | Auto-generated OpenAPI docs |

## Core Services

- **DocumentAnalyzer** (`services/document_analyzer.py`) — main orchestrator for training, validation, and analysis workflows
- **AnthropicService** (`services/anthropic_service.py`) — Claude API calls, message caching, Files API integration
- **PDFEncoder** (`services/pdf_encoder.py`) — PDF to base64, file validation, Anthropic file uploads
- **DatabaseService** (`services/database_service.py`) — all async DB operations
- **FileManager** (`utils/file_manager.py`) — upload handling, path management, validation

## Workflow

1. **Training**: Upload 3 PDFs (sample doc, reference Q&A, question template) → process with Claude → cache training context
2. **Validation**: Upload test document → AI answers questions → user reviews accuracy → provides feedback → approves
3. **Analysis**: Upload new document → AI uses trained context + feedback → generates structured Q&A → user can correct/export

## Code Conventions

### Python (Backend)
- Async/await for all I/O
- Type hints + Pydantic models for validation
- Dependency injection via FastAPI `Depends()`
- Context logging for all operations
- snake_case functions/variables, PascalCase classes, UPPER_SNAKE_CASE constants

### JavaScript (Frontend)
- Vue 3 `<script setup>` Composition API
- Pinia stores for state management
- Tailwind CSS utility classes
- PascalCase components, camelCase variables/functions

## Environment Variables

See `backend/.env.example` for all config. Key variables:
- `ANTHROPIC_API_KEY` — required, Claude API key
- `ANTHROPIC_MODEL` — defaults to claude-sonnet-4-20250514
- `DATABASE_URL` — PostgreSQL async connection string
- `ALLOWED_ORIGINS` — CORS whitelist
- `UPLOAD_DIRECTORY`, `CACHE_DIRECTORY`, `LOG_DIRECTORY` — file paths

## Common Commands

```bash
# Backend
cd backend
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Frontend
cd frontend
npm install
npm run dev
npm run build

# Database migrations
cd backend
alembic upgrade head
alembic revision --autogenerate -m "description"
```

## Logging

Backend writes structured logs to `backend/logs/`:
- `system_events.log`, `document_analysis.log`, `anthropic_api_messages.log`
- `validation_feedback.log`, `answer_corrections.log`, `training_context.log`
- `api_usage_stats.log`

## Important Notes

- PDFs are processed as base64 — no text extraction, Claude reads the PDF directly
- Training context uses Anthropic ephemeral message caching to reduce API costs
- Frontend builds to `frontend/dist/` and is copied to `backend/app/static/` for production
- Max file size: 10MB (configurable)
- The `.env` file contains secrets and must never be committed
