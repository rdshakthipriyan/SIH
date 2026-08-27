from datetime import datetime
from enum import Enum
from typing import List, Dict, Any, Optional, Generic, TypeVar
from uuid import UUID, uuid4
from pydantic import BaseModel, Field, EmailStr

T = TypeVar('T')

class ProvenanceSource(str, Enum):
    PATIENT_REPORTED = "patient_reported"
    DOCUMENT_EXTRACTED = "document_extracted"
    AI_INFERRED = "ai_inferred"
    PHYSICIAN_VERIFIED = "physician_verified"
    PHYSICIAN_ENTERED = "physician_entered"

class Provenance(BaseModel):
    source: ProvenanceSource
    confidence: Optional[float] = None
    evidence_ref: Optional[str] = None
    question_id: Optional[str] = None
    input_mode: Optional[str] = None
    language: Optional[str] = None

class ProvenanceValue(BaseModel, Generic[T]):
    value: T
    provenance: Optional[Provenance] = None

# Patient Details
class IdentifierType(str, Enum):
    ABHA = "abha"
    DEMO_LOCAL = "demo_local"

class PatientDetails(BaseModel):
    patient_id: str
    name: str
    age: int
    sex: str
    preferred_language: str
    identifier_type: IdentifierType
    identifier_value: str

# Consent Details
class ConsentScope(str, Enum):
    HISTORY_CAPTURE = "history_capture"
    DOCUMENT_PROCESSING = "document_processing"
    ABDM_SHARING = "abdm_sharing"

class ConsentDetails(BaseModel):
    granted: bool
    granted_at: datetime
    scope: List[ConsentScope] = []

# Clinical History (with ProvenanceValue wrapper where applicable)
class ClinicalHistory(BaseModel):
    chief_complaint: ProvenanceValue[str]
    hpi: Dict[str, Any] = {}  # History of Present Illness details
    past_medical_history: List[ProvenanceValue[str]] = []
    past_surgical_history: List[ProvenanceValue[str]] = []
    medications: List[ProvenanceValue[Dict[str, Any]]] = []
    allergies: List[ProvenanceValue[str]] = []
    family_history: List[ProvenanceValue[str]] = []
    personal_social_history: Dict[str, Any] = {}
    review_of_systems: Dict[str, Any] = {}

# AYUSH Assessment
class AyushAssessment(BaseModel):
    trividha: Dict[str, Any] = {}
    ashtavidha: Dict[str, Any] = {}
    dashavidha: Dict[str, Any] = {}
    agni: Dict[str, Any] = {}
    koshtha: Dict[str, Any] = {}
    ahara: Dict[str, Any] = {}
    vihara: Dict[str, Any] = {}
    nidana: Dict[str, Any] = {}
    namaste_candidate_codes: List[ProvenanceValue[str]] = []

# Documents
class DocumentType(str, Enum):
    PRESCRIPTION = "prescription"
    LAB_REPORT = "lab_report"
    DISCHARGE_SUMMARY = "discharge_summary"
    IMAGING_REPORT = "imaging_report"
    OTHER = "other"
    UNKNOWN = "unknown"

class DocumentInfo(BaseModel):
    document_id: UUID
    type: DocumentType
    upload_date: datetime
    storage_path: str
    ocr_raw_text: Optional[str] = None
    extracted_entities: List[Dict[str, Any]] = []
    confidence: Optional[float] = None

# Red Flags
class RedFlag(BaseModel):
    flag: str
    triggered_at: datetime
    detail: str

# AI Summary
class AISummary(BaseModel):
    content: Dict[str, Any] = {}
    generated_at: datetime
    model: str

# Physician Review
class PhysicianReview(BaseModel):
    reviewed_by: str
    reviewed_at: datetime
    edits: List[Dict[str, Any]] = []
    final_diagnosis: Optional[str] = None
    namaste_code: Optional[str] = None
    icd11_tm2_code: Optional[str] = None
    treatment_plan: Optional[str] = None

# Authoritative ClinicalCase Schema
class ClinicalCase(BaseModel):
    id: UUID = Field(default_factory=uuid4)
    version: str = "1.0.0"
    session_id: UUID
    patient: PatientDetails
    consent: ConsentDetails
    clinical_history: ClinicalHistory
    ayush_assessment: AyushAssessment
    documents: List[DocumentInfo] = []
    red_flags: List[RedFlag] = []
    ai_summary: Optional[AISummary] = None
    physician_review: Optional[PhysicianReview] = None

    class Config:
        from_attributes = True

# Session Schemas
class SessionCreate(BaseModel):
    patient_id: str
    name: str
    age: int
    sex: str
    preferred_language: str
    identifier_type: IdentifierType
    identifier_value: str
    consent_scope: List[ConsentScope]

class SessionResponse(BaseModel):
    session_id: UUID
    token: str
    clinical_case: ClinicalCase

class PhysicianLogin(BaseModel):
    email: EmailStr
    password: str

class Token(BaseModel):
    access_token: str
    token_type: str
