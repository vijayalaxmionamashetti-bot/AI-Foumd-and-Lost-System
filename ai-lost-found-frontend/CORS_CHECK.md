# CORS Configuration & Connection Verification Guide

This document verifies the Cross-Origin Resource Sharing (CORS) setup between the React frontend and the FastAPI backend.

---

## 1. Overview of Communication

- **Frontend Origin**: `http://localhost:5173` (Vite dev server)
- **Backend Origin**: `http://127.0.0.1:8000` (FastAPI + Uvicorn)

---

## 2. Backend CORS Settings (`backend/app/main.py`)

In `backend/app/main.py`, CORS is configured as follows:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows requests from http://localhost:5173
    allow_credentials=True,
    allow_methods=["*"],  # Allows GET, POST, PUT, DELETE, PATCH, OPTIONS
    allow_headers=["*"],
)
```

---

## 3. Frontend API Base URL (`ai-lost-found-frontend/src/services/api.js`)

In `src/services/api.js`, Axios is initialized with:

```javascript
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000';
```

---

## 4. Verification Checklist

1. **Backend Server Running**:
   ```bash
   python run_server.py
   ```
   Ensure server responds at `http://127.0.0.1:8000/health`.

2. **Frontend Running**:
   ```bash
   cd ai-lost-found-frontend
   npm run dev
   ```

3. **Check Connection Badge**:
   Look at the header in the web application—the **Connection Status** badge will show `Healthy / Connected` in green when the API connection is successful.
