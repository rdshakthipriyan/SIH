from datetime import datetime, timezone
from typing import Dict, Any, List
from backend.app.schemas.clinical_case import RedFlag

def evaluate_red_flags(answers: Dict[str, Any]) -> List[RedFlag]:
    red_flags: List[RedFlag] = []
    now = datetime.now(timezone.utc)

    # Convert all text fields to lowercase for keyword matching
    text_corpus = " ".join([
        str(val).lower() for key, val in answers.items() 
        if isinstance(val, str)
    ])

    # Rule 1: Chest pain + breathing difficulty + sudden onset
    chief_complaint = str(answers.get("chief_complaint", "")).lower()
    hpi_onset = str(answers.get("hpi_onset", "")).lower()
    ros_symptoms = answers.get("ros_symptoms", [])
    if not isinstance(ros_symptoms, list):
        ros_symptoms = []
    
    ros_symptoms_lower = [str(x).lower() for x in ros_symptoms]

    has_chest_pain = (chief_complaint == "chest_pain" or "chest pain" in text_corpus)
    has_breathing_diff = ("ros_breathless" in ros_symptoms_lower or "breathing" in text_corpus or "breathless" in text_corpus)
    is_sudden = (hpi_onset in ["today", "yesterday"])

    if has_chest_pain and has_breathing_diff and is_sudden:
        red_flags.append(RedFlag(
            flag="ACUTE_CARDIORESPIRATORY_ALERT",
            triggered_at=now,
            detail="Patient reported sudden onset of chest pain accompanied by breathing difficulty."
        ))

    # Rule 2: Sudden severe headache + vision change / weakness on one side (stroke pattern)
    has_headache = (chief_complaint == "headache" or "headache" in text_corpus)
    try:
        severity = int(answers.get("hpi_severity", 0))
    except (ValueError, TypeError):
        severity = 0
        
    has_vision_or_weakness = (
        "vision" in text_corpus or 
        "weakness" in text_corpus or 
        "double vision" in text_corpus or
        "numbness" in text_corpus or
        "stroke" in text_corpus
    )
    
    if has_headache and severity >= 8 and is_sudden and has_vision_or_weakness:
        red_flags.append(RedFlag(
            flag="ACUTE_NEUROLOGICAL_ALERT",
            triggered_at=now,
            detail="Patient reported sudden severe headache (severity >= 8/10) accompanied by neurological signs (weakness/vision changes)."
        ))

    # Rule 3: Severe abdominal pain + rigid abdomen / vomiting blood
    has_abd_pain = (chief_complaint == "abdominal_pain" or "abdominal pain" in text_corpus)
    has_rigid_or_blood = (
        "blood" in text_corpus or 
        "vomit blood" in text_corpus or 
        "rigid" in text_corpus or 
        "hematemesis" in text_corpus
    )
    if has_abd_pain and severity >= 8 and has_rigid_or_blood:
        red_flags.append(RedFlag(
            flag="ACUTE_ABDOMINAL_ALERT",
            triggered_at=now,
            detail="Patient reported severe abdominal pain (severity >= 8/10) with flags for bleeding or rigidity."
        ))

    # Rule 4: Active suicidal ideation
    suicide_keywords = ["suicide", "suicidal", "kill myself", "end my life", "தற்கொலை", "சாக"]
    if any(kw in text_corpus for kw in suicide_keywords):
        red_flags.append(RedFlag(
            flag="ACTIVE_SUICIDAL_IDEATION_ALERT",
            triggered_at=now,
            detail="Active suicidal ideation disclosed in free-text fields. Route to staff immediately."
        ))

    return red_flags
