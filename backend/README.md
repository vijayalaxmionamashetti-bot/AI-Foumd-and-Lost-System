# AI-Powered Smart Lost & Found System — Backend API

A complete, production-ready FastAPI backend for an **AI-Powered Smart Lost & Found Management System**, integrated with **MongoDB Atlas** and **OpenRouter AI API**.

---

## 🚀 Features

- **User Authentication**: Simple registration & login with role management (`student`, `admin`).
- **Item Management (CRUD)**: Complete endpoints to report, query, update, filter, and delete lost and found items.
- **AI Item Categorization**: AI-driven auto-extraction of category, subcategory, color, brand, and keywords.
- **AI Description Improvement**: Smart enhancement of user-submitted lost/found descriptions.
- **AI Matching Engine**: Automatic cross-comparison of lost vs. found items calculating `match_score` (0-100), `likely_match`, and detailed reasoning.
- **Automatic Top-Match Search**: Auto-search top candidate matches for any reported lost/found item.
- **Match Management**: Persist, list, view, and delete verified matches.
- **Dashboard Stats API**: Real-time analytical statistics for items, statuses, and recovery rates.
- **Database Indexing**: PyMongo integration with MongoDB Atlas indexing for optimized search.

---

## 🛠️ Technology Stack

- **Framework**: Python 3.11+ & FastAPI
- **Web Server**: Uvicorn
- **Database**: MongoDB Atlas via `pymongo`
- **AI Service**: OpenRouter API via `httpx`
- **Validation**: Pydantic v2 & `python-multipart`
- **Environment Management**: `python-dotenv`

---

## 📂 Project Structure

```text
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                   # App entrypoint, CORS, routers, dashboard & health check
│   ├── config.py                 # Environment variables configuration
│   ├── database.py               # MongoDB Atlas connection & indexing
│   ├── models/                   # Database document creators
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── item.py
│   │   └── match.py
│   ├── schemas/                  # Pydantic request & response models
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── item.py
│   │   ├── match.py
│   │   └── ai.py
│   ├── routes/                   # API endpoint routers
│   │   ├── __init__.py
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── items.py
│   │   ├── matches.py
│   │   └── ai.py
│   ├── services/                 # AI service integration
│   │   ├── __init__.py
│   │   └── openrouter_service.py # OpenRouter API implementation
│   └── utils/                    # Helper functions & serializers
│       ├── __init__.py
│       └── helpers.py
├── .env                          # Local environment variables (git-ignored)
├── .env.example                  # Environment template file
├── .gitignore                    # Git ignore file
├── requirements.txt              # Required dependencies
└── README.md                     # Documentation
```

---

## ⚙️ Environment Variables

Create `.env` inside `backend/`:

```env
MONGODB_URI=your_mongodb_atlas_connection_string
MONGODB_DATABASE=ai_lost_found
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=google/gemini-2.5-flash
```

---

## 📦 Installation & Setup

1. **Navigate to backend directory**:
   ```bash
   cd backend
   ```

2. **Create and activate a virtual environment**:
   - **Windows**:
     ```powershell
     python -m venv venv
     .\venv\Scripts\activate
     ```
   - **Linux/macOS**:
     ```bash
     python3 -m venv venv
     source venv/bin/activate
     ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the Development Server**:
   ```bash
   uvicorn app.main:app --reload
   ```

---

## 📑 Interactive Documentation (Swagger UI)

Once running, access the interactive API docs at:
- **Swagger UI**: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- **ReDoc**: [http://127.0.0.1:8000/redoc](http://127.0.0.1:8000/redoc)

---

## 🌐 API Route Summary

| Module | Method | Endpoint | Description |
| :--- | :--- | :--- | :--- |
| **Auth** | `POST` | `/api/auth/register` | Register new user |
| | `POST` | `/api/auth/login` | Login user |
| **Users** | `GET` | `/api/users/{user_id}` | Get user profile |
| | `PUT` | `/api/users/{user_id}` | Update user info |
| | `DELETE` | `/api/users/{user_id}` | Delete user account |
| | `GET` | `/api/users/{user_id}/items` | Get items reported by user |
| **Items** | `POST` | `/api/items` | Report lost or found item |
| | `GET` | `/api/items` | List items (with filter/search) |
| | `GET` | `/api/items/{item_id}` | Get single item details |
| | `PUT` | `/api/items/{item_id}` | Update item metadata |
| | `DELETE` | `/api/items/{item_id}` | Delete item |
| | `PATCH` | `/api/items/{item_id}/status` | Update item status |
| **AI** | `POST` | `/api/ai/categorize` | Auto-categorize item |
| | `POST` | `/api/ai/improve-description` | Enhance item description |
| | `POST` | `/api/ai/match` | Evaluate lost vs found match |
| | `GET` | `/api/items/{item_id}/matches` | Auto-search top 5 candidate matches |
| **Matches** | `GET` | `/api/matches` | List saved matches |
| | `GET` | `/api/matches/{match_id}` | Get match details |
| | `DELETE` | `/api/matches/{match_id}` | Delete match record |
| **Dashboard**| `GET` | `/api/dashboard/stats` | Retrieve aggregate statistics |
| **System** | `GET` | `/` | API Root message |
| | `GET` | `/health` | Health check & DB status |
