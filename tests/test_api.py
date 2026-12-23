from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.main import app

# Isolated in-memory SQLite database for automated testing
SQLALCHEMY_TEST_URL = "sqlite://"
engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base.metadata.create_all(bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

def test_health_check():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

def test_auth_and_protected_cafe_flow():
    # 1. Register user
    reg = client.post("/users/", json={"email": "dev@example.com", "password": "Password123"})
    assert reg.status_code == 201

    # 2. Login to get JWT token
    login = client.post(
        "/auth/token",
        data={"username": "dev@example.com", "password": "Password123"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Unauthenticated POST fails with 401
    cafe_payload = {
        "name": "Test Work Hub",
        "map_url": "https://google.com",
        "img_url": "https://example.com",
        "location": "Yaba, Lagos",
        "seats": "30+",
        "has_wifi": True,
    }
    unauth = client.post("/cafes/", json=cafe_payload)
    assert unauth.status_code == 401

    # 4. Authenticated POST succeeds with 201 and sets owner_id
    created = client.post("/cafes/", json=cafe_payload, headers=headers)
    assert created.status_code == 201
    assert created.json()["owner_id"] == 1
