# AI-Powered Smart Lost & Found Management System — Backend

A modern, high-performance RESTful API backend built with **FastAPI**, **MongoDB Atlas**, and **OpenRouter AI** for managing lost and found item reports, performing intelligent AI categorization, description enhancement, and automated lost/found item matching.

---

## 🌟 Key Features

- **Authentication & User Management**: User registration, login, profile updates, and user-specific report history.
- **Lost & Found Items Management**: Full CRUD operations for lost and found items with search, filters (type, status, category, location), and status lifecycle transitions (`active`, `possible_match`, `claimed`, `returned`, `closed`).
- **AI-Powered Item Categorization**: Extract structured attributes (category, subcategory, color, brand, keywords) from raw descriptions using OpenRouter AI.
- **AI Description Improvement**: Rewrite concise/vague item descriptions into clear, polite, and detailed reports.
- **AI Item Matching**: Intelligent semantic comparison between lost and found items to compute match scores, likelihood, and explanations.
- **Automatic Candidate Matching**: Automatically evaluates top active candidate matches of opposing item types.
- **Dashboard Statistics**: Aggregate live database metrics for system reporting and analytics.
- **Interactive Swagger Documentation**: Standard OpenAPI UI available out of the box at `/docs`.

---

## 🛠️ Technology Stack

- **Framework**: Python 3.11+ / FastAPI
- **Web Server**: Uvicorn
- **Database**: MongoDB Atlas (`pymongo`)
- **Validation**: Pydantic v2
- **AI Integration**: OpenRouter API (`httpx`)
- **Environment Management**: `python-dotenv`

---

## 📁 Project Structure

```text
backend/
│
├── app/
│   ├── __init__.py
│   ├── main.py                # FastAPI entry point & middleware
│   ├── config.py              # Environment settings loader
│   ├── database.py            # MongoDB Atlas connection & indexing
│   │
│   ├── models/                # Domain models & enumerations
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── item.py
│   │   └── match.py
│   │
│   ├── schemas/               # Pydantic validation schemas
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── item.py
│   │   └── match.py
│   │
│   ├── routes/                # API endpoints
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── items.py
│   │   ├── matches.py
│   │   ├── ai.py
│   │   └── dashboard.py
│   │
│   ├── services/              # External service integrations
│   │   ├── __init__.py
│   │   └── openrouter_service.py # OpenRouter AI service
│   │
│   └── utils/                 # Utility functions & helpers
│       ├── __init__.py
│       └── helpers.py
│
├── .env                       # Environment variables (git-ignored)
├── .env.example               # Template environment configuration
├── .gitignore
├── requirements.txt           # Python dependencies
└── README.md
```

---

## 🚀 Getting Started

### 1. Prerequisites

- Python 3.11 or higher
- MongoDB Atlas database cluster
- OpenRouter API key

### 2. Environment Setup

Create a virtual environment:

```bash
python -m venv venv
```

Activate virtual environment:

- **Windows**:
  ```cmd
  venv\Scripts\activate
  ```
- **macOS/Linux**:
  ```bash
  source venv/bin/activate
  ```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Environment Variables Configuration

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Configure your credentials inside `.env`:

```env
MONGODB_URI=your_mongodb_atlas_connection_string
MONGODB_DATABASE=ai_lost_found
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=google/gemini-2.5-flash
```

---

## 🏃 Running the Application

From inside the `backend` folder, run Uvicorn:

```bash
uvicorn app.main:app --reload
```

The server will start at: `http://127.0.0.1:8000`

---

## 📖 API Documentation & Swagger UI

FastAPI automatically generates interactive API docs. Access them at:

- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 📌 API Endpoint Summary

| Category | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| **System** | `GET` | `/` | API status message |
| **System** | `GET` | `/health` | Service health & database connectivity |
| **Auth** | `POST` | `/api/auth/register` | Register new user |
| **Auth** | `POST` | `/api/auth/login` | Authenticate user |
| **Users** | `GET` | `/api/users/{user_id}` | Fetch user profile |
| **Users** | `PUT` | `/api/users/{user_id}` | Update user profile |
| **Users** | `DELETE` | `/api/users/{user_id}` | Delete user account |
| **Users** | `GET` | `/api/users/{user_id}/items` | List items reported by user |
| **Items** | `POST` | `/api/items` | Create lost or found report |
| **Items** | `GET` | `/api/items` | List items with search/filtering |
| **Items** | `GET` | `/api/items/{item_id}` | Get single item details |
| **Items** | `PUT` | `/api/items/{item_id}` | Update item details |
| **Items** | `DELETE` | `/api/items/{item_id}` | Delete item report |
| **Items** | `PATCH` | `/api/items/{item_id}/status` | Update item status |
| **AI** | `POST` | `/api/ai/categorize` | Extract AI categorization from item text |
| **AI** | `POST` | `/api/ai/improve-description` | Enhance item description text |
| **AI** | `POST` | `/api/ai/match` | Perform AI comparison between lost & found items |
| **AI** | `GET` | `/api/items/{item_id}/matches` | Automatic match candidate search |
| **Matches** | `GET` | `/api/matches` | List saved match records |
| **Matches** | `GET` | `/api/matches/{match_id}` | Get single match record |
| **Matches** | `DELETE` | `/api/matches/{match_id}` | Delete match record |
| **Dashboard** | `GET` | `/api/dashboard/stats` | Dashboard statistics breakdown |
