# 🛡️ LoanGuard AI — Indian Loan Agreement Intelligence Platform

AI-powered analysis of Indian bank, NBFC, and credit card loan agreements.
Detects RBI violations, calculates EMI deviations, and generates escalation letters.

## Tech Stack
- **Backend**: FastAPI + Groq (llama3-70b-8192) + ChromaDB + ReportLab
- **Frontend**: React + Vite + TypeScript + TailwindCSS + Framer Motion
- **LLM**: Groq free tier — OpenAI-compatible endpoint

## Quick Start

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # Add your GROQ_API_KEY
uvicorn app.main:app --reload
