import uuid
from datetime import datetime, timezone
from typing import Dict, Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core.database import get_db
from backend.app.api.v1.sessions import get_current_user_or_session
from backend.app.models.clinical_case import ClinicalCaseModel, UserModel
from backend.app.schemas.clinical_case import (
    ClinicalCase,
    ClinicalHistory,
    AyushAssessment,
    ProvenanceValue,
    Provenance,
    ProvenanceSource
)
from backend.app.schemas.clinical_history import ClinicalHistorySubmission
from backend.app.services.conversation.questionnaire_schema import QUESTIONNAIRE
from backend.app.services.conversation.red_flags import evaluate_red_flags

router = APIRouter(tags=["clinical_history"])

# Endpoint to fetch questionnaire schema
@router.get("/questionnaire/schema")
def get_questionnaire_schema(language: str = "en"):
    if language not in ["en", "ta"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported language. Supported languages are 'en' and 'ta'."
        )
        
    schema = []
    for q in QUESTIONNAIRE:
        text = q.question_text.ta if language == "ta" else q.question_text.en
        options = []
        if q.options:
            for opt in q.options:
                options.append({
                    "id": opt.id,
                    "label": opt.label.ta if language == "ta" else opt.label.en
                })
        
        branching = []
        if q.branching:
            for b in q.branching:
                branching.append(b.model_dump())

        schema.append({
            "id": q.id,
            "step": q.step,
            "section": q.section,
            "type": q.type,
            "question_text": text,
            "required": q.required,
            "options": options if options else None,
            "branching": branching if branching else None
        })
    return schema

def authorize_session_access(session_id: str, current_auth: dict, db: Session) -> bool:
    auth_sub = current_auth["sub"]
    # 1. Accessing own session
    if auth_sub == session_id:
        return True
    # 2. Accessing as a registered physician
    physician = db.query(UserModel).filter(UserModel.email == auth_sub).first()
    if physician:
        return True
    return False

# Retrieve ClinicalCase history
@router.get("/cases/{session_id}/history", response_model=ClinicalCase)
def get_clinical_history(session_id: str, db: Session = Depends(get_db), current_auth = Depends(get_current_user_or_session)):
    if not authorize_session_access(session_id, current_auth, db):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to access this session case"
        )
    
    db_case = db.query(ClinicalCaseModel).filter(ClinicalCaseModel.session_id == uuid.UUID(session_id)).first()
    if not db_case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clinical case not found")
        
    return ClinicalCase(**db_case.data)

# Put a draft version of the history (Autosave)
@router.put("/cases/{session_id}/history/draft")
def save_history_draft(session_id: str, submission: ClinicalHistorySubmission, db: Session = Depends(get_db), current_auth = Depends(get_current_user_or_session)):
    if not authorize_session_access(session_id, current_auth, db):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to update this session case"
        )
    if submission.language not in ["en", "ta"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported language. Supported languages are 'en' and 'ta'."
        )
        
    db_case = db.query(ClinicalCaseModel).filter(ClinicalCaseModel.session_id == uuid.UUID(session_id)).first()
    if not db_case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clinical case not found")

    # Load existing ClinicalCase and store raw draft answers inside data
    case_data = dict(db_case.data)
    
    # Store draft answers in clinical_history metadata or as an extra field
    mapped_history = map_submission_to_clinical_history(submission)
    case_data["clinical_history"] = mapped_history.model_dump(mode="json")
    
    # We can also keep raw answers inside draft storage in JSON
    case_data["draft_answers"] = submission.answers
    case_data["preferred_language"] = submission.language

    db_case.data = case_data
    db.commit()
    return {"message": "Draft saved successfully"}

# Final submit history (Authoritative Validation + Red Flags evaluation)
@router.post("/cases/{session_id}/history", response_model=ClinicalCase)
def submit_clinical_history(session_id: str, submission: ClinicalHistorySubmission, db: Session = Depends(get_db), current_auth = Depends(get_current_user_or_session)):
    if not authorize_session_access(session_id, current_auth, db):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to submit for this session case"
        )
    if submission.language not in ["en", "ta"]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Unsupported language. Supported languages are 'en' and 'ta'."
        )

    db_case = db.query(ClinicalCaseModel).filter(ClinicalCaseModel.session_id == uuid.UUID(session_id)).first()
    if not db_case:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clinical case not found")

    # Authoritative Backend Validation: check required questions in schema
    for q in QUESTIONNAIRE:
        ans = submission.answers.get(q.id)
        
        # 1. Required fields validation
        if q.required:
            if ans is None or ans == "" or (isinstance(ans, list) and len(ans) == 0):
                if q.id in ["chief_complaint", "chief_complaint_details", "hpi_onset", "hpi_progression", "hpi_severity"]:
                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail=f"Validation failed: Question '{q.id}' is required."
                    )
        
        # 2. Options validation for choice/select questions
        if ans is not None and ans != "":
            if q.type == "select" and q.options:
                valid_ids = [opt.id for opt in q.options]
                if ans not in valid_ids:
                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail=f"Validation failed: Value '{ans}' is not a valid option for question '{q.id}'."
                    )
            elif q.type == "multiselect" and q.options:
                if not isinstance(ans, list):
                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail=f"Validation failed: Value for multiselect question '{q.id}' must be a list."
                    )
                valid_ids = [opt.id for opt in q.options]
                for item in ans:
                    if item not in valid_ids:
                        raise HTTPException(
                            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                            detail=f"Validation failed: Value '{item}' in selection is not a valid option for question '{q.id}'."
                        )
            
            # 3. Severity range validation
            elif q.type == "scale" and q.id == "hpi_severity":
                try:
                    severity = int(ans)
                    if severity < 0 or severity > 10:
                        raise ValueError()
                except (ValueError, TypeError):
                    raise HTTPException(
                        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                        detail=f"Validation failed: hpi_severity must be an integer between 0 and 10."
                    )

    # Evaluate red flags on final submission
    triggered_red_flags = evaluate_red_flags(submission.answers)

    # Map answers to ClinicalHistory
    mapped_history = map_submission_to_clinical_history(submission)

    case_data = dict(db_case.data)
    case_data["clinical_history"] = mapped_history.model_dump(mode="json")
    
    # Update red flags
    case_data["red_flags"] = [rf.model_dump(mode="json") for rf in triggered_red_flags]
    case_data["preferred_language"] = submission.language
    # Clean draft
    if "draft_answers" in case_data:
        del case_data["draft_answers"]

    db_case.data = case_data
    db.commit()
    db.refresh(db_case)

    return ClinicalCase(**db_case.data)

def map_submission_to_clinical_history(submission: ClinicalHistorySubmission) -> ClinicalHistory:
    answers = submission.answers
    lang = submission.language
    mode = submission.input_mode
    
    def make_prov(q_id: str) -> Provenance:
        return Provenance(
            source=ProvenanceSource.PATIENT_REPORTED,
            confidence=1.0,
            question_id=q_id,
            input_mode=mode,
            language=lang
        )

    # Chief complaint
    cc_val = answers.get("chief_complaint", "")
    cc_details = answers.get("chief_complaint_details", "")
    full_cc = f"{cc_val.capitalize()}: {cc_details}" if cc_details else cc_val
    
    chief_complaint = ProvenanceValue[str](
        value=full_cc,
        provenance=make_prov("chief_complaint")
    )

    # HPI
    hpi_fields = ["hpi_onset", "hpi_progression", "hpi_severity", "hpi_location", "hpi_character"]
    hpi = {}
    for f in hpi_fields:
        if f in answers:
            hpi[f] = {
                "value": answers[f],
                "provenance": make_prov(f).model_dump(mode="json")
            }

    # PMH
    past_medical_history = []
    pmh_conds = answers.get("pmh_conditions", [])
    if isinstance(pmh_conds, list):
        for cond in pmh_conds:
            if cond != "none":
                past_medical_history.append(ProvenanceValue[str](
                    value=cond,
                    provenance=make_prov("pmh_conditions")
                ))
    pmh_details = answers.get("pmh_details", "")
    if pmh_details:
        past_medical_history.append(ProvenanceValue[str](
            value=f"Additional PMH: {pmh_details}",
            provenance=make_prov("pmh_details")
        ))

    # PSH
    past_surgical_history = []
    psh_any = answers.get("psh_any", "")
    if psh_any == "yes":
        psh_details = answers.get("psh_details", [])
        if isinstance(psh_details, list):
            for surg in psh_details:
                surg_str = f"{surg.get('procedure', '')} ({surg.get('year', 'N/A')}) - {surg.get('details', '')}"
                past_surgical_history.append(ProvenanceValue[str](
                    value=surg_str,
                    provenance=make_prov("psh_details")
                ))
    else:
        past_surgical_history.append(ProvenanceValue[str](
            value="No prior surgeries reported",
            provenance=make_prov("psh_any")
        ))

    # Medications
    medications = []
    meds_any = answers.get("meds_any", "")
    if meds_any == "yes":
        meds_details = answers.get("meds_details", [])
        if isinstance(meds_details, list):
            for med in meds_details:
                medications.append(ProvenanceValue[Dict[str, Any]](
                    value=med,
                    provenance=make_prov("meds_details")
                ))
    else:
        medications.append(ProvenanceValue[Dict[str, Any]](
            value={"status": "No current medications"},
            provenance=make_prov("meds_any")
        ))

    # Allergies
    allergies = []
    allergies_any = answers.get("allergies_any", "")
    if allergies_any == "yes":
        all_details = answers.get("allergies_details", [])
        if isinstance(all_details, list):
            for al in all_details:
                all_str = f"{al.get('allergy', '')}: {al.get('reaction', 'N/A')}"
                allergies.append(ProvenanceValue[str](
                    value=all_str,
                    provenance=make_prov("allergies_details")
                ))
    else:
        allergies.append(ProvenanceValue[str](
            value="No known allergies",
            provenance=make_prov("allergies_any")
        ))

    # Family history
    family_history = []
    fam_conds = answers.get("family_conditions", [])
    if isinstance(fam_conds, list):
        for cond in fam_conds:
            if cond != "none":
                family_history.append(ProvenanceValue[str](
                    value=f"Family: {cond}",
                    provenance=make_prov("family_conditions")
                ))
    fam_details = answers.get("family_details", "")
    if fam_details:
        family_history.append(ProvenanceValue[str](
            value=f"Additional Family history: {fam_details}",
            provenance=make_prov("family_details")
        ))

    # Personal History
    personal_fields = ["personal_smoking", "personal_alcohol", "personal_tobacco", "personal_diet", "personal_sleep", "personal_exercise", "personal_occupation"]
    personal_social_history = {}
    for f in personal_fields:
        if f in answers:
            personal_social_history[f] = {
                "value": answers[f],
                "provenance": make_prov(f).model_dump(mode="json")
            }

    # Review of Systems
    review_of_systems = {}
    ros_syms = answers.get("ros_symptoms", [])
    if isinstance(ros_syms, list):
        for sym in ros_syms:
            review_of_systems[sym] = {
                "value": True,
                "provenance": make_prov("ros_symptoms").model_dump(mode="json")
            }

    return ClinicalHistory(
        chief_complaint=chief_complaint,
        hpi=hpi,
        past_medical_history=past_medical_history,
        past_surgical_history=past_surgical_history,
        medications=medications,
        allergies=allergies,
        family_history=family_history,
        personal_social_history=personal_social_history,
        review_of_systems=review_of_systems
    )
