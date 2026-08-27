import uuid
from datetime import datetime, timezone
from backend.app.schemas.clinical_case import (
    ClinicalCase,
    PatientDetails,
    ConsentDetails,
    ConsentScope,
    IdentifierType,
    ClinicalHistory,
    AyushAssessment,
    ProvenanceValue,
    Provenance,
    ProvenanceSource
)

def test_provenance_value_validation():
    prov = Provenance(
        source=ProvenanceSource.PATIENT_REPORTED,
        confidence=0.9,
        evidence_ref="speech_segment_0"
    )
    val = ProvenanceValue[str](value="Headache", provenance=prov)
    
    assert val.value == "Headache"
    assert val.provenance.source == "patient_reported"
    assert val.provenance.confidence == 0.9
    assert val.provenance.evidence_ref == "speech_segment_0"

def test_clinical_case_minimum_valid():
    session_id = uuid.uuid4()
    patient = PatientDetails(
        patient_id="P12345",
        name="Rajesh Kumar",
        age=45,
        sex="Male",
        preferred_language="Hindi",
        identifier_type=IdentifierType.DEMO_LOCAL,
        identifier_value="L-98765"
    )
    
    consent = ConsentDetails(
        granted=True,
        granted_at=datetime.now(timezone.utc),
        scope=[ConsentScope.HISTORY_CAPTURE, ConsentScope.DOCUMENT_PROCESSING]
    )
    
    history = ClinicalHistory(
        chief_complaint=ProvenanceValue[str](
            value="Fever",
            provenance=Provenance(source=ProvenanceSource.PATIENT_REPORTED, confidence=1.0)
        )
    )
    
    ayush = AyushAssessment()
    
    clinical_case = ClinicalCase(
        session_id=session_id,
        patient=patient,
        consent=consent,
        clinical_history=history,
        ayush_assessment=ayush
    )
    
    # Dump and verify serialization
    data = clinical_case.model_dump()
    assert data["version"] == "1.0.0"
    assert data["patient"]["name"] == "Rajesh Kumar"
    assert data["clinical_history"]["chief_complaint"]["value"] == "Fever"
    assert len(data["documents"]) == 0
    assert len(data["red_flags"]) == 0
