# Cafe Wi-Fi Directory API

A RESTful backend API for discovering and managing remote-work-friendly cafes—tracking Wi-Fi availability, power sockets, seating capacity, call friendliness, and coffee prices.

I originally built this project in Flask and rebuilt it from the ground up with **FastAPI** to adopt modern Python typing, automatic request/response validation, modular routing, and token-based ownership security.

## Key Features

* **Full Cafe CRUD & Filtering:** Create, read, update (`PATCH`), and delete cafe listings with case-insensitive location search (`?location=`) and Wi-Fi filtering (`?has_wifi=`).
* **Strict Data Validation:** Uses **Pydantic v2** schemas (`CafeCreate`, `CafeUpdate`, `CafeResponse`) to validate incoming payloads, enforce URL formatting, and prevent sensitive fields from leaking in responses.
* **Authentication & Resource Ownership:** Implements **OAuth2 with JWT (`PyJWT`)** and **Argon2** password hashing (`pwdlib`). Public users can browse cafes, while creating, editing, or deleting a cafe requires a valid Bearer token—and only the user who created a cafe can modify or delete it (`403 Forbidden` otherwise).
* **Modern SQLAlchemy 2.0 Layer:** Uses typed `DeclarativeBase` models, scoped request database sessions via FastAPI Dependency Injection (`Depends(get_db)`), and a PostgreSQL-ready connection setup.
* **Interactive API Documentation:** Auto-generated Swagger UI (`/docs`) and ReDoc (`/redoc`) with built-in Bearer token authorization.
* **Automated Test Suite:** Includes `pytest` integration tests using an isolated in-memory SQLite database via `app.dependency_overrides`.

## Tech Stack

* **Framework:** FastAPI (Starlette + Uvicorn)
* **Database & ORM:** SQLAlchemy 2.0 (SQLite for local development, PostgreSQL-compatible)
* **Validation & Settings:** Pydantic v2 & `pydantic-settings`
* **Security:** `PyJWT` (HS256 tokens) & `pwdlib[argon2]`
* **Testing:** `pytest` & FastAPI `TestClient`

## Project Structure

```text
cafe-wifi-fastapi/
├── app/
│   ├── routers/
│   │   ├── auth.py        # OAuth2 login & JWT token issuance (/auth/token)
│   │   ├── cafes.py       # Public read & owner-protected CRUD routes (/cafes)
│   │   └── users.py       # User registration & profile lookup (/users)
│   ├── config.py          # Typed environment configuration (.env)
│   ├── database.py        # SQLAlchemy engine, SessionLocal, and get_db dependency
│   ├── main.py            # FastAPI app initialization, health check, and routers
│   ├── models.py          # SQLAlchemy 2.0 User and Cafe tables
│   ├── schemas.py         # Pydantic request/response schemas
│   └── security.py        # Argon2 password hashing, JWT creation, and current_user dependency
├── tests/
│   └── test_api.py        # Automated endpoint & auth flow tests
├── .env.example           # Environment variable template
├── .gitignore
├── pyproject.toml         # Pytest path configuration
└── requirements.txt
```

## API Endpoints Overview

| Method | Endpoint | Access | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Public | Service health and environment check |
| `POST` | `/users/` | Public | Register a new user account |
| `GET` | `/users/{user_id}` | Public | Retrieve public user profile details |
| `POST` | `/auth/token` | Public | Authenticate with email & password to receive a JWT |
| `GET` | `/cafes/` | Public | List cafes with optional `location`, `has_wifi`, and `limit` filters |
| `GET` | `/cafes/{cafe_id}` | Public | Retrieve details for a single cafe |
| `POST` | `/cafes/` | Authenticated | Add a new cafe (linked to the authenticated user) |
| `PATCH` | `/cafes/{cafe_id}` | Owner Only | Partially update an existing cafe |
| `DELETE` | `/cafes/{cafe_id}` | Owner Only | Delete a cafe listing |

## Local Setup & Running

### 1. Clone the repository & create a virtual environment

```bash
git clone https://github.com/Sammy-Softway/cafe-wifi-fastapi.git
cd cafe-wifi-fastapi
python -m venv .venv
```

Activate the virtual environment:

* **Windows (PowerShell):**
  ```powershell
  .\.venv\Scripts\Activate.ps1
  ```
* **macOS / Linux:**
  ```bash
  source .venv/bin/activate
  ```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

Copy `.env.example` to `.env` and set your own `SECRET_KEY`:

```bash
cp .env.example .env
```

### 4. Start the development server

```bash
fastapi dev app/main.py
```

Once running, open **Swagger UI** at `http://127.0.0` to test endpoints interactively.

## Running Tests

Run the automated test suite from the project root:

```bash
pytest -v
```

## Project Reflection

### 1. What was easy?
Coming from Flask, the core backend concepts—HTTP methods, status codes, relational database tables, and modular routing—already felt familiar. Splitting routes with `APIRouter` felt very natural since it works a lot like Flask Blueprints, and having FastAPI automatically generate interactive Swagger docs at `/docs` without extra setup made testing my endpoints much faster than I was used to.

### 2. What was hard?
The biggest mental shift was separating my SQLAlchemy database models (`models.py`) from my Pydantic API schemas (`schemas.py`), and getting used to modern SQLAlchemy 2.0 query syntax (`select()`, `scalars()`, `Mapped`) instead of the older Flask-SQLAlchemy style I learned first. Dealing with small real-world details—like converting Pydantic's `HttpUrl` fields with `mode="json"` so SQLite wouldn't complain, or configuring `pyproject.toml` so `pytest` could locate my `app` package cleanly—also took a bit of patience to debug and understand properly.

### 3. How I might improve for the next project? / What I would do differently?
For my next build, I want to use PostgreSQL from day one instead of SQLite and set up Alembic to handle database migrations properly rather than relying on `Base.metadata.create_all()`. I also plan to write my `pytest` tests alongside each feature as I build it—including more edge cases like testing `403 Forbidden` responses when one user tries to edit another user's data—instead of saving testing for the final day.

### 4. What was my biggest learning from today?
Seeing how FastAPI's Dependency Injection (`Depends`) connects everything together cleanly. Chaining `get_db` into `get_current_user` to decode a JWT token, verify the active user, and enforce ownership rules (`401 Unauthorized` vs. `403 Forbidden`) showed me how real production APIs stay secure and organized without repeating boilerplate code in every route.
