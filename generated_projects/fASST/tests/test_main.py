import pytest
from httpx import AsyncClient
from main import app
from app.database import Base, get_db
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker

# ----------------------------------------------------------------------
# Test configuration
# ----------------------------------------------------------------------
# Use an in‑memory SQLite database for fast, isolated tests.
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="session")
async def async_engine():
    """
    Create a fresh async engine for the test session.
    """
    test_engine = create_async_engine(TEST_DATABASE_URL, echo=False, future=True)
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield test_engine
    await test_engine.dispose()


@pytest.fixture
async def db_session(async_engine):
    """
    Provide a transactional session for each test and roll back afterwards.
    """
    async_session_factory = sessionmaker(
        bind=async_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )
    async with async_session_factory() as session:
        async with session.begin():
            yield session
        await session.rollback()


@pytest.fixture
async def client(db_session, monkeypatch):
    """
    Override the FastAPI dependency that provides a DB session so that
    each test uses the isolated in‑memory database.
    """
    async def override_get_db():
        async with db_session as session:
            yield session

    monkeypatch.setattr("app.database.get_db", override_get_db)
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac


# ----------------------------------------------------------------------
# Tests
# ----------------------------------------------------------------------
@pytest.mark.asyncio
async def test_create_and_get_todo(client: AsyncClient):
    """
    End‑to‑end test that creates a Todo item and then retrieves it.
    """
    # ---- Create a new Todo ------------------------------------------------
    create_resp = await client.post(
        "/api/v1/todos",
        json={"title": "Test Todo", "description": "Integration test"},
    )
    assert create_resp.status_code == 201
    created = create_resp.json()
    assert "id" in created
    assert created["title"] == "Test Todo"
    assert created["description"] == "Integration test"
    assert created["completed"] is False

    todo_id = created["id"]

    # ---- Retrieve the created Todo ----------------------------------------
    get_resp = await client.get(f"/api/v1/todos/{todo_id}")
    assert get_resp.status_code == 200
    fetched = get_resp.json()
    assert fetched == created


@pytest.mark.asyncio
async def test_update_todo(client: AsyncClient):
    """
    Verify that a Todo can be updated partially.
    """
    # Create a Todo first
    resp = await client.post(
        "/api/v1/todos",
        json={"title": "Original", "description": "To be updated"},
    )
    todo = resp.json()
    todo_id = todo["id"]

    # Update only the title
    update_resp = await client.put(
        f"/api/v1/todos/{todo_id}",
        json={"title": "Updated Title"},
    )
    assert update_resp.status_code == 200
    updated = update_resp.json()
    assert updated["title"] == "Updated Title"
    assert updated["description"] == "To be updated"
    assert updated["completed"] is False


@pytest.mark.asyncio
async def test_delete_todo(client: AsyncClient):
    """
    Ensure that a Todo can be deleted and is no longer accessible.
    """
    # Create a Todo
    resp = await client.post(
        "/api/v1/todos",
        json={"title": "Will be deleted"},
    )
    todo_id = resp.json()["id"]

    # Delete the Todo
    del_resp = await client.delete(f"/api/v1/todos/{todo_id}")
    assert del_resp.status_code == 204

    # Verify it no longer exists
    get_resp = await client.get(f"/api/v1/todos/{todo_id}")
    assert get_resp.status_code == 404