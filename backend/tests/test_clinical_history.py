import os
import uuid
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Set environment to test before imports
os.environ["ENVIRONMENT"] = "test"

from backend.app.main import app
from backend.app.core.database import Base, get_db
from backend.app.core.config import settings
from backend.app.models.clinical_case import ClinicalCaseModel

# Setup test database engine and session
test_engine = create_engine(settings.TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)

@pytest.fixture(scope="function", autouse=True)
def setup_test_db():
    Base.metadata.create_all(bind=test_engine)
    yield
    Base.metadata.drop_all(bind=test_engine)

@pytest.fixture
def client():
    # Override get_db
    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()
    
    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)

def test_fetch_questionnaire_schema(client):
    res = client.get("/api/v1/questionnaire/schema?language=en")
    assert res.status_code == 200
    data = res.json()
    assert len(data) > 0
    assert data[0]["id"] == "chief_complaint"
    assert data[0]["question_text"] == "What is your main problem today?"

def test_draft_saving_and_retrieval(client):
    # 1. Start a session
    start_payload = {
        "patient_id": "P-456",
        "name": "David Miller",
        "age": 42,
        "sex": "Male",
        "preferred_language": "English",
        "identifier_type": "demo_local",
        "identifier_value": "DL-456",
        "consent_scope": ["history_capture"]
    }
    start_res = client.post("/api/v1/sessions/start", json=start_payload)
    assert start_res.status_code == 200
    session_id = start_res.json()["session_id"]
    token = start_res.json()["token"]

    # 2. Put a draft
    headers = {"Authorization": f"Bearer {token}"}
    draft_payload = {
        "answers": {
            "chief_complaint": "cough",
            "chief_complaint_details": "dry cough since 3 days"
        },
        "language": "en",
        "input_mode": "touch"
    }
    draft_res = client.put(f"/api/v1/cases/{session_id}/history/draft", json=draft_payload, headers=headers)
    assert draft_res.status_code == 200
    assert draft_res.json()["message"] == "Draft saved successfully"

    # 3. Retrieve draft via history endpoint
    get_res = client.get(f"/api/v1/cases/{session_id}/history", headers=headers)
    assert get_res.status_code == 200
    case_data = get_res.json()
    assert case_data["clinical_history"]["chief_complaint"]["value"] == "Cough: dry cough since 3 days"
    assert case_data["patient"]["preferred_language"] == "English"

def test_final_submission_validation_and_red_flags(client):
    # 1. Start session
    start_payload = {
        "patient_id": "P-789",
        "name": "Sarah Connor",
        "age": 28,
        "sex": "Female",
        "preferred_language": "Tamil",
        "identifier_type": "demo_local",
        "identifier_value": "DL-789",
        "consent_scope": ["history_capture"]
    }
    start_res = client.post("/api/v1/sessions/start", json=start_payload)
    session_id = start_res.json()["session_id"]
    token = start_res.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 2. Try final submission with missing required field (HPI onset missing)
    invalid_payload = {
        "answers": {
            "chief_complaint": "fever",
            "chief_complaint_details": "High fever"
        },
        "language": "ta",
        "input_mode": "touch"
    }
    fail_res = client.post(f"/api/v1/cases/{session_id}/history", json=invalid_payload, headers=headers)
    assert fail_res.status_code == 422
    assert "required" in fail_res.json()["detail"]

    # 3. Submit valid answers triggering Cardiorespiratory Alert Red Flag
    valid_payload = {
        "answers": {
            "chief_complaint": "chest_pain",
            "chief_complaint_details": "severe tightness in my chest",
            "hpi_onset": "today",
            "hpi_progression": "worse",
            "hpi_severity": 9,
            "ros_symptoms": ["ros_breathless"]
        },
        "language": "en",
        "input_mode": "touch"
    }
    success_res = client.post(f"/api/v1/cases/{session_id}/history", json=valid_payload, headers=headers)
    assert success_res.status_code == 200
    case_data = success_res.json()
    assert case_data["clinical_history"]["chief_complaint"]["value"] == "Chest_pain: severe tightness in my chest"
    
    # Verify Red Flag triggered
    assert len(case_data["red_flags"]) == 1
    assert case_data["red_flags"][0]["flag"] == "ACUTE_CARDIORESPIRATORY_ALERT"

def test_unauthorized_cross_case_access(client):
    # Create Case A
    start_a = client.post("/api/v1/sessions/start", json={
        "patient_id": "P-A", "name": "Patient A", "age": 20, "sex": "Male",
        "preferred_language": "English", "identifier_type": "demo_local", "identifier_value": "DL-A",
        "consent_scope": ["history_capture"]
    })
    session_id_a = start_a.json()["session_id"]
    token_a = start_a.json()["token"]

    # Create Case B
    start_b = client.post("/api/v1/sessions/start", json={
        "patient_id": "P-B", "name": "Patient B", "age": 25, "sex": "Female",
        "preferred_language": "English", "identifier_type": "demo_local", "identifier_value": "DL-B",
        "consent_scope": ["history_capture"]
    })
    session_id_b = start_b.json()["session_id"]

    # Attempt to access Case B with Token A (should fail)
    headers = {"Authorization": f"Bearer {token_a}"}
    bad_res = client.get(f"/api/v1/cases/{session_id_b}/history", headers=headers)
    assert bad_res.status_code == 403
    assert "Not authorized" in bad_res.json()["detail"]

def test_unsupported_language_validation(client):
    # 1. Test fetching schema with bad language
    res = client.get("/api/v1/questionnaire/schema?language=fr")
    assert res.status_code == 400
    assert "Unsupported language" in res.json()["detail"]

    # 2. Test submitting case with bad language
    start_res = client.post("/api/v1/sessions/start", json={
        "patient_id": "P-LANG-BAD", "name": "Patient Lang", "age": 30, "sex": "Male",
        "preferred_language": "English", "identifier_type": "demo_local", "identifier_value": "DL-L",
        "consent_scope": ["history_capture"]
    })
    session_id = start_res.json()["session_id"]
    token = start_res.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    payload = {
        "answers": {"chief_complaint": "fever"},
        "language": "fr",
        "input_mode": "touch"
    }
    submit_res = client.post(f"/api/v1/cases/{session_id}/history", json=payload, headers=headers)
    assert submit_res.status_code == 400

def test_invalid_option_id_validation(client):
    start_res = client.post("/api/v1/sessions/start", json={
        "patient_id": "P-OPT-BAD", "name": "Patient Opt", "age": 30, "sex": "Male",
        "preferred_language": "English", "identifier_type": "demo_local", "identifier_value": "DL-O",
        "consent_scope": ["history_capture"]
    })
    session_id = start_res.json()["session_id"]
    token = start_res.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Invalid option for chief_complaint ('broken_bone' is not valid option in QUESTIONNAIRE)
    payload = {
        "answers": {
            "chief_complaint": "broken_bone",
            "chief_complaint_details": "broke my finger",
            "hpi_onset": "today",
            "hpi_progression": "worse",
            "hpi_severity": 5
        },
        "language": "en",
        "input_mode": "touch"
    }
    submit_res = client.post(f"/api/v1/cases/{session_id}/history", json=payload, headers=headers)
    assert submit_res.status_code == 422
    assert "not a valid option" in submit_res.json()["detail"]

def test_invalid_severity_range_validation(client):
    start_res = client.post("/api/v1/sessions/start", json={
        "patient_id": "P-SEV-BAD", "name": "Patient Sev", "age": 30, "sex": "Male",
        "preferred_language": "English", "identifier_type": "demo_local", "identifier_value": "DL-S",
        "consent_scope": ["history_capture"]
    })
    session_id = start_res.json()["session_id"]
    token = start_res.json()["token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Invalid severity scale value (15 is outside 0-10)
    payload = {
        "answers": {
            "chief_complaint": "fever",
            "chief_complaint_details": "hot fever",
            "hpi_onset": "today",
            "hpi_progression": "worse",
            "hpi_severity": 15
        },
        "language": "en",
        "input_mode": "touch"
    }
    submit_res = client.post(f"/api/v1/cases/{session_id}/history", json=payload, headers=headers)
    assert submit_res.status_code == 422
    assert "hpi_severity must be an integer between 0 and 10" in submit_res.json()["detail"]

