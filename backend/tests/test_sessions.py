import os
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Set environment to test before importing database config
os.environ["ENVIRONMENT"] = "test"

from backend.app.core.config import settings
settings.ENVIRONMENT = "test"

from backend.app.main import app
from backend.app.core.database import Base, get_db

# Setup test database engine and session
test_engine = create_engine(settings.TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

@pytest.fixture(scope="function", autouse=True)
def setup_test_db():
    # Recreate tables before each test
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)

@pytest.fixture
def db_session():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

# Override get_db dependency in FastAPI app
def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

client = TestClient(app)

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"
    assert response.json()["environment"] == "test"

def test_session_lifecycle():
    # 1. Start a session
    payload = {
        "patient_id": "P-TEST-101",
        "name": "Jane Doe",
        "age": 30,
        "sex": "Female",
        "preferred_language": "English",
        "identifier_type": "demo_local",
        "identifier_value": "DL-101",
        "consent_scope": ["history_capture", "document_processing"]
    }
    
    response = client.post("/api/v1/sessions/start", json=payload)
    assert response.status_code == 200
    data = response.json()
    assert "token" in data
    assert "session_id" in data
    session_id = data["session_id"]
    token = data["token"]
    
    # 2. Access session case using the session token
    headers = {"Authorization": f"Bearer {token}"}
    case_response = client.get(f"/api/v1/sessions/{session_id}", headers=headers)
    assert case_response.status_code == 200
    case_data = case_response.json()
    assert case_data["patient"]["name"] == "Jane Doe"
    assert case_data["consent"]["granted"] is True

def test_physician_registration_and_login():
    # 1. Register physician
    reg_payload = {
        "email": "doctor@medikiosk.in",
        "password": "securepassword123"
    }
    reg_response = client.post("/api/v1/sessions/physician/register", json=reg_payload)
    assert reg_response.status_code == 201
    
    # 2. Login physician
    login_response = client.post("/api/v1/sessions/physician/login", json=reg_payload)
    assert login_response.status_code == 200
    login_data = login_response.json()
    assert "access_token" in login_data
    assert login_data["token_type"] == "bearer"
    doc_token = login_data["access_token"]
    
    # 3. Start a patient session
    patient_payload = {
        "patient_id": "P-TEST-202",
        "name": "John Smith",
        "age": 52,
        "sex": "Male",
        "preferred_language": "Tamil",
        "identifier_type": "abha",
        "identifier_value": "12-3456-7890-1234",
        "consent_scope": ["history_capture", "document_processing", "abdm_sharing"]
    }
    start_resp = client.post("/api/v1/sessions/start", json=patient_payload)
    session_id = start_resp.json()["session_id"]
    
    # 4. Access patient session as physician
    doc_headers = {"Authorization": f"Bearer {doc_token}"}
    case_resp = client.get(f"/api/v1/sessions/{session_id}", headers=doc_headers)
    assert case_resp.status_code == 200
    assert case_resp.json()["patient"]["name"] == "John Smith"
