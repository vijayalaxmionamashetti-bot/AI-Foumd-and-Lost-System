# AI-Powered Smart Lost & Found Management System — Backend

A modular, production-ready RESTful backend built with **FastAPI**, **MongoDB Atlas**, and **OpenRouter AI API** for an intelligent Lost & Found management application.

---

## 🚀 Features

- **User Authentication & Management**: Registration, Login, Profile updates, and User Item tracking.
- **Lost & Found Items CRUD**: Create, read, search (with filtering by type, status, category, location, and keywords), update, status transitions, and deletion.
- **AI-Powered Item Categorization**: Automatically extracts categories, subcategories, colors, brands, and keywords using OpenRouter LLM (`google/gemini-2.5-flash`).
- **AI-Powered Description Improvement**: Enhances brief user reports into clear, detailed descriptions.
- **AI Match Engine**: Compares lost vs. found items on name, description, category, color, brand, location, and date to generate a `match_score` (0-100), `likely_match` flag, and clear explanation.
- **Automatic Candidate Matching**: Automatically evaluates top active candidate items of the opposite type.
- **Match Record Management**: Store and query historical AI match evaluations.
- **Dashboard Analytics**: Real-time stats on total, lost, found, active, claimed, returned, and closed items.
- **Interactive OpenAPI Documentation**: Built-in Swagger UI & ReDoc.

---

## 🛠️ Technology Stack

- **Framework**: FastAPI (Python 3.11+)
- **Server**: Uvicorn
- **Database**: MongoDB Atlas via PyMongo driver
- **AI Engine**: OpenRouter API (`httpx`)
- **Validation**: Pydantic v2
- **Config**: python-dotenv

---

## 📁 Project Structure

```text
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                # FastAPI Application & Lifecycle
│   ├── config.py              # Configuration & Environment loading
│   ├── database.py            # MongoDB Atlas connection & indexing
│   ├── models/                # Database Document Factories
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── item.py
│   │   └── match.py
│   ├── schemas/               # Pydantic Request & Response Schemas
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── item.py
│   │   ├── match.py
│   │   └── ai.py
│   ├── routes/                # REST API Endpoints
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── items.py
│   │   ├── matches.py
│   │   ├── ai.py
│   │   └── dashboard.py
│   ├── services/              # External Integrations (OpenRouter AI)
│   │   ├── __init__.py
│   │   └── openrouter_service.py
│   └── utils/                 # Helpers (ObjectId conversion, serialization)
│       ├── __init__.py
│       └── helpers.py
├── .env                       # Environment Variables (Secrets)
├── .env.example               # Environment Variables Template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## ⚙️ Installation & Setup

### 1. Clone & Navigate to Project

```bash
cd backend
```

### 2. Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create `.env` file from `.env.example`:

```env
MONGODB_URI=your_mongodb_atlas_connection_string
MONGODB_DATABASE=ai_lost_found
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=google/gemini-2.5-flash
```

---

## 🏃 Running the Backend Server

Start the server using Uvicorn:

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://127.0.0.1:8000`.

---

## 📖 API Documentation & Swagger UI

FastAPI automatically generates interactive API documentation:

- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 📌 API Endpoint Summary

| Category | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| **System** | `GET` | `/` | API Status Message |
| **System** | `GET` | `/health` | Health Check (DB & AI connection) |
| **Auth** | `POST` | `/api/auth/register` | Register new user |
| **Auth** | `POST` | `/api/auth/login` | Login user |
| **Users** | `GET` | `/api/users/{user_id}` | Get user details |
| **Users** | `PUT` | `/api/users/{user_id}` | Update user profile |
| **Users** | `DELETE` | `/api/users/{user_id}` | Delete user |
| **Users** | `GET` | `/api/users/{user_id}/items` | Get items reported by user |
| **Items** | `POST` | `/api/items` | Create lost or found item report |
| **Items** | `GET` | `/api/items` | List items (filters: type, status, category, location, search) |
| **Items** | `GET` | `/api/items/{item_id}` | Get item details |
| **Items** | `PUT` | `/api/items/{item_id}` | Update item details |
| **Items** | `DELETE` | `/api/items/{item_id}` | Delete item |
| **Items** | `PATCH` | `/api/items/{item_id}/status` | Update item status (active, claimed, returned, etc.) |
| **AI** | `POST` | `/api/ai/categorize` | Categorize item using AI |
| **AI** | `POST` | `/api/ai/improve-description` | Enhance description using AI |
| **AI** | `POST` | `/api/ai/match` | Compare lost & found items with AI match score |
| **AI** | `GET` | `/api/items/{item_id}/matches` | Find top 5 AI candidate matches for an item |
| **Matches** | `GET` | `/api/matches` | Get saved match records |
| **Matches** | `GET` | `/api/matches/{match_id}` | Get single match record |
| **Matches** | `DELETE` | `/api/matches/{match_id}` | Delete match record |
| **Dashboard**| `GET` | `/api/dashboard/stats` | Get aggregated system statistics |

---

## 🔒 Security Note

This repository is configured as a minimal prototype backend:
- Passwords are stored in plain text per prototype specifications.
- CORS is configured to allow all origins (`*`) for easy frontend integration.
