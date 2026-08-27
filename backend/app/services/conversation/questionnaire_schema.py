from typing import List, Dict, Any, Optional
from pydantic import BaseModel

class LocalizedText(BaseModel):
    en: str
    ta: str

class Option(BaseModel):
    id: str
    label: LocalizedText

class BranchingRule(BaseModel):
    depends_on_question_id: str
    condition_value: Any
    action: str  # "show" | "hide" | "skip_to"

class QuestionDefinition(BaseModel):
    id: str
    step: int
    section: str
    type: str  # "text" | "select" | "multiselect" | "scale" | "medications" | "surgeries" | "allergies"
    question_text: LocalizedText
    required: bool = False
    options: Optional[List[Option]] = None
    branching: Optional[List[BranchingRule]] = None

QUESTIONNAIRE: List[QuestionDefinition] = [
    # Step 1: Chief Complaint
    QuestionDefinition(
        id="chief_complaint",
        step=1,
        section="chief_complaint",
        type="select",
        question_text=LocalizedText(
            en="What is your main problem today?",
            ta="இன்றைய உங்கள் முக்கிய பிரச்சனை என்ன?"
        ),
        required=True,
        options=[
            Option(id="fever", label=LocalizedText(en="Fever", ta="காய்ச்சல்")),
            Option(id="cough", label=LocalizedText(en="Cough", ta="இருமல்")),
            Option(id="headache", label=LocalizedText(en="Headache", ta="தலைவலி")),
            Option(id="chest_pain", label=LocalizedText(en="Chest pain", ta="நெஞ்சு வலி")),
            Option(id="abdominal_pain", label=LocalizedText(en="Abdominal pain", ta="வயிற்று வலி")),
            Option(id="back_pain", label=LocalizedText(en="Back pain", ta="முதுகு வலி")),
            Option(id="vomiting", label=LocalizedText(en="Vomiting", ta="வாந்தி")),
            Option(id="diarrhea", label=LocalizedText(en="Diarrhea", ta="வயிற்றுப்போக்கு")),
            Option(id="other", label=LocalizedText(en="Other problem", ta="இதர பிரச்சனை"))
        ]
    ),
    QuestionDefinition(
        id="chief_complaint_details",
        step=1,
        section="chief_complaint",
        type="text",
        question_text=LocalizedText(
            en="Please describe your main problem in detail:",
            ta="உங்கள் முக்கிய பிரச்சனையை விரிவாக விளக்கவும்:"
        ),
        required=True
    ),
    # Step 2: HPI
    QuestionDefinition(
        id="hpi_onset",
        step=2,
        section="hpi",
        type="select",
        question_text=LocalizedText(
            en="When did this problem start?",
            ta="இந்த பிரச்சனை எப்போது தொடங்கியது?"
        ),
        required=True,
        options=[
            Option(id="today", label=LocalizedText(en="Today", ta="இன்று")),
            Option(id="yesterday", label=LocalizedText(en="Yesterday", ta="நேற்று")),
            Option(id="few_days", label=LocalizedText(en="A few days ago", ta="சில நாட்களுக்கு முன்பு")),
            Option(id="week", label=LocalizedText(en="More than a week ago", ta="ஒரு வாரத்திற்கு முன்பு")),
            Option(id="month", label=LocalizedText(en="More than a month ago", ta="ஒரு மாதத்திற்கு முன்பு")),
            Option(id="not_sure", label=LocalizedText(en="Not sure", ta="தெரியவில்லை"))
        ]
    ),
    QuestionDefinition(
        id="hpi_progression",
        step=2,
        section="hpi",
        type="select",
        question_text=LocalizedText(
            en="Is the problem getting better or worse?",
            ta="உங்கள் பிரச்சனை மேம்படுகிறதா அல்லது மோசமாகிறதா?"
        ),
        required=True,
        options=[
            Option(id="better", label=LocalizedText(en="Getting better", ta="மேம்படுகிறது")),
            Option(id="worse", label=LocalizedText(en="Getting worse", ta="மோசமாகிறது")),
            Option(id="same", label=LocalizedText(en="Staying the same", ta="ஒரே மாதிரியாக இருக்கிறது"))
        ]
    ),
    QuestionDefinition(
        id="hpi_severity",
        step=2,
        section="hpi",
        type="scale",
        question_text=LocalizedText(
            en="How severe is the pain/discomfort? (0 = No pain, 10 = Severe pain)",
            ta="வலி/அசௌகரியம் எவ்வளவு கடுமையாக உள்ளது? (0 = வலி இல்லை, 10 = கடுமையான வலி)"
        ),
        required=True
    ),
    QuestionDefinition(
        id="hpi_location",
        step=2,
        section="hpi",
        type="text",
        question_text=LocalizedText(
            en="Where exactly is the pain or discomfort located?",
            ta="வலி அல்லது அசௌகரியம் சரியாக எங்குள்ளது?"
        ),
        required=False
    ),
    QuestionDefinition(
        id="hpi_character",
        step=2,
        section="hpi",
        type="text",
        question_text=LocalizedText(
            en="What does it feel like? (e.g., sharp, dull ache, burning, throbbing)",
            ta="உணர்வு எப்படி உள்ளது? (எ.கா. கூர்மையான, லேசான வலி, எரிச்சல், துடிப்பு)"
        ),
        required=False
    ),
    # Step 3: Past Medical History
    QuestionDefinition(
        id="pmh_conditions",
        step=3,
        section="past_medical_history",
        type="multiselect",
        question_text=LocalizedText(
            en="Have you had any of the following health conditions?",
            ta="பின்வரும் உடல்நலப் பிரச்சனைகள் ஏதேனும் உங்களுக்கு உள்ளதா?"
        ),
        required=False,
        options=[
            Option(id="diabetes", label=LocalizedText(en="Diabetes", ta="நீரிழிவு நோய்")),
            Option(id="hypertension", label=LocalizedText(en="Hypertension (High BP)", ta="உயர் இரத்த அழுத்தம்")),
            Option(id="heart_disease", label=LocalizedText(en="Heart Disease", ta="இருதய நோய்")),
            Option(id="asthma", label=LocalizedText(en="Asthma / Breathing issue", ta="ஆஸ்துமா / சுவாசப் பிரச்சனை")),
            Option(id="tuberculosis", label=LocalizedText(en="Tuberculosis (TB)", ta="காசநோய் (TB)")),
            Option(id="kidney_disease", label=LocalizedText(en="Kidney Disease", ta="சிறுநீரக நோய்")),
            Option(id="liver_disease", label=LocalizedText(en="Liver Disease", ta="கல்லீரல் நோய்")),
            Option(id="thyroid_disease", label=LocalizedText(en="Thyroid Issue", ta="தைராய்டு பிரச்சனை")),
            Option(id="none", label=LocalizedText(en="None of these", ta="இவற்றில் எதுவுமில்லை"))
        ]
    ),
    QuestionDefinition(
        id="pmh_details",
        step=3,
        section="past_medical_history",
        type="text",
        question_text=LocalizedText(
            en="Please provide details about any medical conditions or list any not shown above:",
            ta="பட்டியலிடப்படாத இதர நோய்கள் ஏதேனும் இருந்தால் அதன் விவரங்களை வழங்கவும்:"
        ),
        required=False
    ),
    # Step 4: Past Surgical History
    QuestionDefinition(
        id="psh_any",
        step=4,
        section="past_surgical_history",
        type="select",
        question_text=LocalizedText(
            en="Have you had any previous surgeries or major procedures?",
            ta="உங்களுக்கு முந்தைய அறுவை சிகிச்சைகள் அல்லது பெரிய சிகிச்சைகள் ஏதேனும் நடந்துள்ளதா?"
        ),
        required=True,
        options=[
            Option(id="yes", label=LocalizedText(en="Yes", ta="ஆம்")),
            Option(id="no", label=LocalizedText(en="No", ta="இல்லை")),
            Option(id="not_sure", label=LocalizedText(en="Not sure", ta="தெரியவில்லை"))
        ]
    ),
    QuestionDefinition(
        id="psh_details",
        step=4,
        section="past_surgical_history",
        type="surgeries",
        question_text=LocalizedText(
            en="Please add your previous surgeries/procedures:",
            ta="முந்தைய அறுவை சிகிச்சைகள்/சிகிச்சை விவரங்களை சேர்க்கவும்:"
        ),
        required=False,
        branching=[
            BranchingRule(depends_on_question_id="psh_any", condition_value="yes", action="show")
        ]
    ),
    # Step 5: Medications
    QuestionDefinition(
        id="meds_any",
        step=5,
        section="medications",
        type="select",
        question_text=LocalizedText(
            en="Are you currently taking any medicines?",
            ta="நீங்கள் தற்போது ஏதேனும் மருந்துகளை உட்கொள்கிறீர்களா?"
        ),
        required=True,
        options=[
            Option(id="yes", label=LocalizedText(en="Yes", ta="ஆம்")),
            Option(id="no", label=LocalizedText(en="No", ta="இல்லை")),
            Option(id="not_sure", label=LocalizedText(en="Not sure", ta="தெரியவில்லை"))
        ]
    ),
    QuestionDefinition(
        id="meds_details",
        step=5,
        section="medications",
        type="medications",
        question_text=LocalizedText(
            en="Please list the medicines you are currently taking:",
            ta="தற்போது உட்கொள்ளும் மருந்துகளின் விவரங்களை பட்டியலிடவும்:"
        ),
        required=False,
        branching=[
            BranchingRule(depends_on_question_id="meds_any", condition_value="yes", action="show")
        ]
    ),
    # Step 6: Allergies
    QuestionDefinition(
        id="allergies_any",
        step=6,
        section="allergies",
        type="select",
        question_text=LocalizedText(
            en="Do you have any medicine or other allergies?",
            ta="உங்களுக்கு மருந்து அல்லது இதர ஒவ்வாமை (Allergy) ஏதேனும் உள்ளதா?"
        ),
        required=True,
        options=[
            Option(id="no", label=LocalizedText(en="No known allergies", ta="ஒவ்வாமை எதுவும் இல்லை")),
            Option(id="yes", label=LocalizedText(en="Yes", ta="ஆம்")),
            Option(id="not_sure", label=LocalizedText(en="Not sure", ta="தெரியவில்லை"))
        ]
    ),
    QuestionDefinition(
        id="allergies_details",
        step=6,
        section="allergies",
        type="allergies",
        question_text=LocalizedText(
            en="Please list your allergies and the reaction they cause:",
            ta="ஒவ்வாமை விவரங்கள் மற்றும் அவை ஏற்படுத்தும் பாதிப்புகளை சேர்க்கவும்:"
        ),
        required=False,
        branching=[
            BranchingRule(depends_on_question_id="allergies_any", condition_value="yes", action="show")
        ]
    ),
    # Step 7: Family History
    QuestionDefinition(
        id="family_conditions",
        step=7,
        section="family_history",
        type="multiselect",
        question_text=LocalizedText(
            en="Does anyone in your close family (parents, siblings) have any of these conditions?",
            ta="உங்கள் நெருங்கிய குடும்ப உறுப்பினர்களுக்கு (பெற்றோர், உடன்பிறந்தோர்) பின்வரும் பாதிப்புகள் ஏதேனும் உள்ளதா?"
        ),
        required=False,
        options=[
            Option(id="diabetes", label=LocalizedText(en="Diabetes", ta="நீரிழிவு நோய்")),
            Option(id="hypertension", label=LocalizedText(en="Hypertension (High BP)", ta="உயர் இரத்த அழுத்தம்")),
            Option(id="heart_disease", label=LocalizedText(en="Heart Disease", ta="இருதய நோய்")),
            Option(id="cancer", label=LocalizedText(en="Cancer", ta="புற்றுநோய்")),
            Option(id="stroke", label=LocalizedText(en="Stroke", ta="பக்கவாதம்")),
            Option(id="none", label=LocalizedText(en="No significant history", ta="குறிப்பிடத்தக்க பாதிப்பு இல்லை"))
        ]
    ),
    QuestionDefinition(
        id="family_details",
        step=7,
        section="family_history",
        type="text",
        question_text=LocalizedText(
            en="Please add details about your family medical history if any:",
            ta="குடும்ப மருத்துவ வரலாறு ஏதேனும் இருந்தால் கூடுதல் விவரங்களை வழங்கவும்:"
        ),
        required=False
    ),
    # Step 8: Personal History
    QuestionDefinition(
        id="personal_smoking",
        step=8,
        section="personal_social_history",
        type="select",
        question_text=LocalizedText(
            en="Do you smoke?",
            ta="நீங்கள் புகைப்பிடிப்பவரா?"
        ),
        required=True,
        options=[
            Option(id="never", label=LocalizedText(en="Never", ta="இல்லை / எப்போதும் இல்லை")),
            Option(id="former", label=LocalizedText(en="Former smoker", ta="முன்னாள் புகைப்பிடிப்பவர்")),
            Option(id="current", label=LocalizedText(en="Current smoker", ta="தற்போது புகைப்பிடிப்பவர்")),
            Option(id="decline", label=LocalizedText(en="Prefer not to say", ta="கூற விரும்பவில்லை"))
        ]
    ),
    QuestionDefinition(
        id="personal_alcohol",
        step=8,
        section="personal_social_history",
        type="select",
        question_text=LocalizedText(
            en="Do you consume alcohol?",
            ta="மது அருந்தும் வழக்கம் உள்ளதா?"
        ),
        required=True,
        options=[
            Option(id="never", label=LocalizedText(en="Never / Lifetime abstainer", ta="இல்லை")),
            Option(id="occasional", label=LocalizedText(en="Occasionally", ta="அவ்வப்போது")),
            Option(id="regular", label=LocalizedText(en="Regularly", ta="வழக்கமாக")),
            Option(id="decline", label=LocalizedText(en="Prefer not to say", ta="கூற விரும்பவில்லை"))
        ]
    ),
    QuestionDefinition(
        id="personal_tobacco",
        step=8,
        section="personal_social_history",
        type="select",
        question_text=LocalizedText(
            en="Do you use smokeless tobacco products?",
            ta="புகையிலை பொருட்களை பயன்படுத்துகிறீர்களா?"
        ),
        required=True,
        options=[
            Option(id="never", label=LocalizedText(en="Never", ta="இல்லை")),
            Option(id="former", label=LocalizedText(en="Former user", ta="முன்னாள் பயனர்")),
            Option(id="current", label=LocalizedText(en="Current user", ta="தற்போது பயன்படுத்துகிறேன்"))
        ]
    ),
    QuestionDefinition(
        id="personal_diet",
        step=8,
        section="personal_social_history",
        type="select",
        question_text=LocalizedText(
            en="What is your usual diet?",
            ta="வழக்கமான உணவு முறை என்ன?"
        ),
        required=True,
        options=[
            Option(id="veg", label=LocalizedText(en="Vegetarian", ta="சைவ உணவு")),
            Option(id="non_veg", label=LocalizedText(en="Non-Vegetarian", ta="அசைவ உணவு")),
            Option(id="egg_veg", label=LocalizedText(en="Eggetarian", ta="முட்டை உணவு")),
            Option(id="vegan", label=LocalizedText(en="Vegan", ta="முழு சைவ உணவு"))
        ]
    ),
    QuestionDefinition(
        id="personal_sleep",
        step=8,
        section="personal_social_history",
        type="select",
        question_text=LocalizedText(
            en="How is your sleep?",
            ta="உங்கள் தூக்கம் எப்படி உள்ளது?"
        ),
        required=True,
        options=[
            Option(id="good", label=LocalizedText(en="Good, restful", ta="நல்ல தூக்கம்")),
            Option(id="disturbed", label=LocalizedText(en="Disturbed / Interrupted", ta="இடையூறான தூக்கம்")),
            Option(id="insufficient", label=LocalizedText(en="Insufficient", ta="போதுமான தூக்கம் இல்லை"))
        ]
    ),
    QuestionDefinition(
        id="personal_exercise",
        step=8,
        section="personal_social_history",
        type="select",
        question_text=LocalizedText(
            en="What is your activity/exercise level?",
            ta="உடற்பயிற்சி அல்லது செயல்பாடு நிலை என்ன?"
        ),
        required=True,
        options=[
            Option(id="sedentary", label=LocalizedText(en="Sedentary (No exercise)", ta="உடற்பயிற்சி இல்லை")),
            Option(id="moderate", label=LocalizedText(en="Moderate (Walks / Light exercise)", ta="மிதமான உடற்பயிற்சி")),
            Option(id="active", label=LocalizedText(en="Active (Regular exercise)", ta="வழக்கமான உடற்பயிற்சி"))
        ]
    ),
    QuestionDefinition(
        id="personal_occupation",
        step=8,
        section="personal_social_history",
        type="text",
        question_text=LocalizedText(
            en="What is your occupation?",
            ta="உங்கள் தொழில் அல்லது வேலை என்ன?"
        ),
        required=False
    ),
    # Step 9: Review of Systems
    QuestionDefinition(
        id="ros_symptoms",
        step=9,
        section="review_of_systems",
        type="multiselect",
        question_text=LocalizedText(
            en="Select any other symptoms you are experiencing today:",
            ta="இன்று உங்களுக்கு இருக்கும் இதர அறிகுறிகளை தேர்ந்தெடுக்கவும்:"
        ),
        required=False,
        options=[
            # General
            Option(id="ros_fever", label=LocalizedText(en="Fever / Chills", ta="காய்ச்சல் / நடுக்கம்")),
            Option(id="ros_fatigue", label=LocalizedText(en="Unusual Fatigue / Weakness", ta="சோர்வு / பலவீனம்")),
            # Respiratory
            Option(id="ros_cough", label=LocalizedText(en="Cough / Sore throat", ta="இருமல் / தொண்டை வலி")),
            Option(id="ros_breathless", label=LocalizedText(en="Shortness of breath", ta="மூச்சு திணறல்")),
            # Cardiovascular
            Option(id="ros_palpitations", label=LocalizedText(en="Fast heartbeats (Palpitations)", ta="நெஞ்சு படபடப்பு")),
            # Gastrointestinal
            Option(id="ros_nausea", label=LocalizedText(en="Nausea / Appetite loss", ta="குமட்டல் / பசியின்மை")),
            Option(id="ros_constipation", label=LocalizedText(en="Constipation / Loose stools", ta="மலச்சிக்கல் / வயிற்றுப்போக்கு")),
            # Neurological
            Option(id="ros_dizziness", label=LocalizedText(en="Dizziness / Giddiness", ta="தலைச்சுற்றல்")),
            # Musculoskeletal
            Option(id="ros_joint_pain", label=LocalizedText(en="Joint pain / Body aches", ta="மூட்டு வலி / உடல் வலி")),
            # Skin
            Option(id="ros_rash", label=LocalizedText(en="Skin rashes / Itching", ta="அரிப்பு / தோல் தடிப்பு")),
            Option(id="none", label=LocalizedText(en="None of these", ta="இவற்றில் எதுவுமில்லை"))
        ]
    )
]
