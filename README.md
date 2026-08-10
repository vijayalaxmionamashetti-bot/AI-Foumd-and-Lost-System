# AI-Powered Smart Lost & Found Management System

An intelligent Lost & Found management system built with **FastAPI**, **MongoDB Atlas**, and **OpenRouter AI**.

## Project Architecture

```text
AI LOST AND FIND SYSTEM/
│
├── backend/                  # FastAPI REST Backend
│   ├── app/                  # Application Source Code
│   │   ├── main.py           # FastAPI entrypoint & router registrations
│   │   ├── config.py         # App configuration & environment loader
│   │   ├── database.py       # MongoDB Atlas connection & indexing
│   │   ├── models/           # Domain models & enumerations
│   │   ├── schemas/          # Pydantic validation schemas
│   │   ├── routes/           # REST API route handlers
│   │   ├── services/         # OpenRouter AI service
│   │   └── utils/            # Helper functions & ObjectId serializers
│   ├── requirements.txt      # Python dependencies
│   └── README.md             # Backend specific documentation
│
├── .env.example              # Environment variables template
├── .gitignore
└── README.md
```

## Quick Start (Backend)

1. Navigate to the `backend` folder:
   ```bash
   cd backend
   ```

2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. Install requirements:
   ```bash
   pip install -r requirements.txt
   ```

4. Configure `.env` (refer to `.env.example`).

5. Run Uvicorn server:
   ```bash
   uvicorn app.main:app --reload
   ```

6. Open Swagger API Docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
