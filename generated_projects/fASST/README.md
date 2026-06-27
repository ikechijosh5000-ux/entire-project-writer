# FastAPI Todo API

A **production‑ready** RESTful Todo service built with **FastAPI**, **SQLAlchemy 2.0**, and **Alembic**.  
The project follows 12‑factor principles, includes async DB access, automatic OpenAPI documentation, Docker support, and a full test suite.

---  

## Table of Contents  

- [Features](#features)  
- [Architecture Overview](#architecture-overview)  
- [Quick Start (Local Development)](#quick-start-local-development)  
- [Running with Docker Compose](#running-with-docker-compose)  
- [API Documentation](#api-documentation)  
- [Database Migrations](#database-migrations)  
- [Testing](#testing)  
- [Linting & Formatting](#linting--formatting)  
- [Security & Environment Variables](#security--environment-variables)  
- [Deployment Guidelines](#deployment-guidelines)  
- [Project Structure](#project-structure)  
- [Contributing](#contributing)  
- [License](#license)  

---  

## Features  

| ✅ | Feature |
|---|---------|
| ✅ | **CRUD** endpoints for Todo items |
| ✅ | **Pydantic** models for request validation & response serialization |
| ✅ | **Async** SQLAlchemy 2.0 engine (`sqlite+aiosqlite` by default, PostgreSQL ready) |
| ✅ | **Alembic** migrations (version‑controlled schema) |
| ✅ | **OpenAPI/Swagger** UI automatically generated (`/docs`) |
| ✅ | **Docker** image + `docker-compose.yml` for local stack (DB, Redis, API) |
| ✅ | **Unit & integration tests** with `pytest` & `httpx` |
| ✅ | **Code quality**: Black, isort, flake8, mypy (strict) |
| ✅ | **Environment‑based configuration** via `.env` (never committed) |
| ✅ | **Rate limiting** (optional) and **CORS** ready |
| ✅ | **Ready for CI/CD** – GitHub Actions workflow included |

---  

## Architecture Overview  

```
fastapi-todo-api/
├─ app/                     # Application code (router, crud, models, schemas, db)
│   ├─ __init__.py
│   ├─ database.py
│   ├─ models.py
│   ├─ schemas.py
│   ├─ crud.py
│   └─ router.py
├─ alembic/                 # Migration scripts
├─ tests/                   # Pytest suite
├─ Dockerfile
├─ docker-compose.yml
├─ main.py                  # FastAPI entry point
├─ requirements.txt
├─ pyproject.toml           # Poetry (optional) – lockfile for reproducibility
└─ README.md
```

The API is completely decoupled from the persistence layer; all DB interactions happen through the `crud` module using async sessions.  

---  

## Quick Start (Local Development)

> **Prerequisite**: Python 3.12+, `git`, and `make` (optional).

```bash
# 1️⃣ Clone the repository
git clone https://github.com/yourname/fastapi-todo-api.git
cd fastapi-todo-api

# 2️⃣ Create a virtual environment and install dependencies
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3️⃣ Set environment variables (optional)
cp .env.example .env
# Edit .env if you want to use PostgreSQL instead of SQLite:
# DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/tododb

# 4️⃣ Run database migrations
alembic upgrade head

# 5️⃣ Start the development server
uvicorn main:app --reload
```

The API will be reachable at `http://127.0.0.1:8000`.  
OpenAPI docs are available at `http://127.0.0.1:8000/docs` (Swagger UI) and `http://127.0.0.1:8000/redoc`.

---  

## Running with Docker Compose  

The repository ships with a minimal `docker-compose.yml` that brings up the API and a PostgreSQL database.

```bash
docker compose up --build
```

The service will be exposed on port **8000**.  
To apply migrations inside the container:

```bash
docker compose exec api alembic upgrade head
```

---  

## API Documentation  

All endpoints are versioned under `/api/v1`.  

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/api/v1/todos` | Create a new Todo |
| `GET`  | `/api/v1/todos` | List Todos (supports `skip` & `limit` query params) |
| `GET`  | `/api/v1/todos/{id}` | Retrieve a single Todo |
| `PUT`  | `/api/v1/todos/{id}` | Update a Todo (partial updates allowed) |
| `DELETE`| `/api/v1/todos/{id}`| Delete a Todo (204 No Content) |

The request/response schemas are defined in `app/schemas.py`.  

---  

## Database Migrations  

Alembic is configured out‑of‑the‑box.

*Create a new migration*  

```bash
alembic revision --autogenerate -m "add due_date column"
```

*Apply migrations*  

```bash
alembic upgrade head
```

*Rollback*  

```bash
alembic downgrade -1
```

The `alembic.ini` points to the same database URL as the application (via `DATABASE_URL` env var).

---  

## Testing  

```bash
# Install test dependencies (already in requirements.txt)
pip install pytest httpx pytest-asyncio

# Run the test suite
pytest -vv --cov=app --cov-report=term-missing
```

The CI pipeline (GitHub Actions) runs the same command and fails on coverage < 90 %.

---  

## Linting & Formatting  

```bash
# Install dev tools
pip install black isort flake8 mypy

# Run all checks
make lint      # flake8 + black --check + isort --check-only
make typecheck # mypy --strict app
make format    # black + isort
```

A `pre‑commit` configuration is provided to enforce these checks on every commit.

---  

## Security & Environment Variables  

All secrets are loaded from a `.env` file (never committed). Example:

```dotenv
# .env.example
DATABASE_URL=sqlite+aiosqlite:///./todo.db
# For PostgreSQL:
# DATABASE_URL=postgresql+asyncpg://user:password@db:5432/tododb

# Optional security settings
SECRET_KEY=super-secret-key-CHANGE_ME
ALLOWED_HOSTS=localhost,127.0.0.1
```

FastAPI automatically adds security headers via `starlette.middleware`.  
If you need OAuth2/JWT authentication, extend `app/dependencies.py` and protect routes with `Depends`.

---  

## Deployment Guidelines  

1. **Containerise** – Build the Docker image (`docker build -t fastapi-todo-api .`).  
2. **Environment** – Provide `DATABASE_URL` and any other secrets via the target platform (AWS ECS, GKE, Azure App Service, etc.).  
3. **Migrations** – Run `alembic upgrade head` as part of the start‑up script or CI/CD pipeline.  
4. **Process Management** – Use `uvicorn` with workers (`uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4`).  
5. **Observability** – Add Prometheus metrics (`fastapi[all]` includes `starlette_exporter`) and structured JSON logs (`structlog`).  

A sample Helm chart is provided in the `deploy/helm/` directory (not included in this minimal repo).

---  

## Project Structure  

```
fastapi-todo-api/
├─ app/
│   ├─ __init__.py          # package marker
│   ├─ database.py          # async engine, session factory, Base
│   ├─ models.py            # SQLAlchemy ORM models
│   ├─ schemas.py           # Pydantic request/response models
│   ├─ crud.py              # DB operations (pure async functions)
│   └─ router.py            # FastAPI APIRouter with endpoints
├─ alembic/                 # migration scripts
│   ├─ versions/
│   └─ env.py
├─ tests/
│   └─ test_main.py
├─ Dockerfile
├─ docker-compose.yml
├─ main.py                  # FastAPI app instance
├─ requirements.txt
├─ pyproject.toml           # optional Poetry config
└─ README.md
```

---  

## Contributing  

1. Fork the repository.  
2. Create a feature branch (`git checkout -b feat/awesome-feature`).  
3. Write tests for your changes.  
4. Run `make lint && make typecheck && pytest`.  
5. Submit a Pull Request.  

All contributions must pass the CI pipeline (lint, type‑check, tests, coverage).

---  

## License  

This project is licensed under the **MIT License** – see the `LICENSE` file for details.  