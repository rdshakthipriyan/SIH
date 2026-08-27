from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field

class SurgeryRecord(BaseModel):
    procedure: str
    year: Optional[str] = None
    details: Optional[str] = None

class MedicationRecord(BaseModel):
    name: str
    dose: Optional[str] = None
    frequency: Optional[str] = None
    duration: Optional[str] = None

class AllergyRecord(BaseModel):
    allergy: str
    reaction: Optional[str] = None

class ClinicalHistorySubmission(BaseModel):
    answers: Dict[str, Any] = Field(..., description="Key-value mapping of stable question IDs to patient answers")
    language: str = Field(default="en", description="Language of the questionnaire (en | ta)")
    input_mode: str = Field(default="touch", description="Input mode used (touch | voice | ocr)")

    class Config:
        from_attributes = True
