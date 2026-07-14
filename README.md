# AI Employee Support Agent

AI-powered employee support assistant for India-focused HR and workplace policy queries.  
The backend uses FastAPI + LangGraph + Groq, and the frontend is a lightweight chat UI.

## Project Structure

- `backend/` - FastAPI app and LangGraph workflow
- `frontend/` - HTML/CSS/JS chat interface
- `employee_db/` - local persisted vector database
- `data/` - local source documents (ignored from git)
- `main.py` - placeholder entry script

## Prerequisites

- Python 3.11+
- A Groq API key

## Setup

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Create your local environment file:

```bash
# macOS / Linux
cp .env.example .env

# Windows (PowerShell)
Copy-Item .env.example .env
```

4. Add your Groq key in `.env`:

```env
GROQ_API_KEY="your_real_key"
```

## Run the Backend API

From the repository root:

```bash
python -m backend.main
```

The API will be available at:

- `http://127.0.0.1:8000/`
- `http://127.0.0.1:8000/docs`

## Run the Frontend

Open `frontend/index.html` in your browser after starting the backend.  
The frontend sends requests to `http://127.0.0.1:8000/chat`.

## GitHub Readiness Notes

- `data/` is intentionally excluded via `.gitignore`.
- `.env` is ignored to prevent leaking secrets.
- `.env.example` is committed for onboarding.

## Security

If a real API key was ever committed or shared, rotate it immediately from your provider dashboard.
