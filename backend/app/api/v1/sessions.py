from datetime import datetime, timezone
import uuid
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from jose import jwt, JWTError
from sqlalchemy.orm import Session

from backend.app.core.config import settings
from backend.app.core.database import get_db
from backend.app.core.security import verify_password, get_password_hash, create_access_token
from backend.app.models.clinical_case import ClinicalCaseModel, UserModel
from backend.app.schemas.clinical_case import (
    ClinicalCase,
    SessionCreate,
    SessionResponse,
    PhysicianLogin,
    Token,
    PatientDetails,
    ConsentDetails,
    ClinicalHistory,
    AyushAssessment,
    ProvenanceValue,
    Provenance,
    ProvenanceSource
)

router = APIRouter(prefix="/sessions", tags=["sessions"])

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="api/v1/sessions/physician/login", auto_error=False)

def get_current_user_or_session(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        subject: str = payload.get("sub")
        if subject is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid token subject",
            )
        return {"sub": subject, "payload": payload}
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )

@router.post("/start", response_model=SessionResponse)
def start_session(payload: SessionCreate, db: Session = Depends(get_db)):
    session_id = uuid.uuid4()
    
    # Initialize the empty ClinicalCase with initial details and patient consent
    # Leaf values created from patient kiosk start with patient_reported provenance
    patient_reported_prov = Provenance(
        source=ProvenanceSource.PATIENT_REPORTED,
        confidence=1.0
    )
    
    initial_case = ClinicalCase(
        id=uuid.uuid4(),
        session_id=session_id,
        patient=PatientDetails(
            patient_id=payload.patient_id,
            name=payload.name,
            age=payload.age,
            sex=payload.sex,
            preferred_language=payload.preferred_language,
            identifier_type=payload.identifier_type,
            identifier_value=payload.identifier_value
        ),
        consent=ConsentDetails(
            granted=True,
            granted_at=datetime.now(timezone.utc),
            scope=payload.consent_scope
        ),
        clinical_history=ClinicalHistory(
            chief_complaint=ProvenanceValue[str](value="", provenance=patient_reported_prov)
        ),
        ayush_assessment=AyushAssessment(),
        documents=[],
        red_flags=[],
        ai_summary=None,
        physician_review=None
    )

    # Save to database
    db_case = ClinicalCaseModel(
        id=initial_case.id,
        session_id=initial_case.session_id,
        patient_id=initial_case.patient.patient_id,
        data=initial_case.model_dump(mode="json")
    )
    db.add(db_case)
    db.commit()
    db.refresh(db_case)

    # Generate a patient session JWT token
    token = create_access_token(subject=str(session_id))

    return SessionResponse(
        session_id=session_id,
        token=token,
        clinical_case=initial_case
    )

@router.get("/{session_id}", response_model=ClinicalCase)
def get_session_case(session_id: str, db: Session = Depends(get_db), current_auth = Depends(get_current_user_or_session)):
    # Verify access: either patient session matches session_id, or user has doctor role
    auth_sub = current_auth["sub"]
    
    # If the token is a patient session token, check it matches the session_id
    if auth_sub != session_id:
        # Check if auth_sub is a valid physician email
        physician = db.query(UserModel).filter(UserModel.email == auth_sub).first()
        if not physician:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not authorized to access this session case"
            )

    try:
        session_uuid = uuid.UUID(session_id)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid session UUID format")

    db_case = db.query(ClinicalCaseModel).filter(ClinicalCaseModel.session_id == session_uuid).first()
    if not db_case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Session clinical case not found")
    
    return ClinicalCase(**db_case.data)

@router.post("/physician/register", status_code=status.HTTP_201_CREATED)
def register_physician(payload: PhysicianLogin, db: Session = Depends(get_db)):
    # Check if user already exists
    existing_user = db.query(UserModel).filter(UserModel.email == payload.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="User with this email already registered"
        )
    
    # Create new user
    new_user = UserModel(
        id=uuid.uuid4(),
        email=payload.email,
        hashed_password=get_password_hash(payload.password),
        role="physician"
    )
    db.add(new_user)
    db.commit()
    return {"message": "Physician registered successfully"}

@router.post("/physician/login", response_model=Token)
def login_physician(payload: PhysicianLogin, db: Session = Depends(get_db)):
    user = db.query(UserModel).filter(UserModel.email == payload.email).first()
    if not user or not verify_password(payload.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    if not user.is_active:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Inactive physician user")
    
    access_token = create_access_token(subject=user.email)
    return Token(access_token=access_token, token_type="bearer")
