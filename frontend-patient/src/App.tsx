import React, { useState, useEffect } from "react";
import { 
  Heart, 
  ChevronRight, 
  ChevronLeft, 
  CheckCircle, 
  AlertTriangle, 
  Activity, 
  Plus, 
  Trash2, 
  Settings,
  User,
  ShieldCheck
} from "lucide-react";

// Translation dictionary for core UI elements
const UI_TRANSLATIONS = {
  en: {
    title: "MediKiosk Intake",
    subtitle: "Allopathy OPD Self-Registration Kiosk",
    select_lang: "Select Language / மொழி தேர்வு",
    mode_selection: "Select Treatment Mode",
    allopathy: "Allopathy (Modern Medicine)",
    allopathy_desc: "General treatment, symptoms screening, and diagnostic reporting.",
    ayurveda: "Ayurveda (AYUSH) - Coming Soon",
    ayurveda_desc: "Traditional holistic healing based on Prakriti and Agni.",
    patient_details: "Patient Registration Details",
    full_name: "Full Name",
    age: "Age",
    sex: "Sex",
    male: "Male",
    female: "Female",
    other: "Other",
    pref_lang: "Preferred Language",
    id_type: "ID Document Type",
    id_value: "ID Document Number",
    consent_title: "Consent Statement",
    consent_body: "I consent to allow MediKiosk to capture my clinical history, process uploaded medical documents, and share clinical summaries with the hospital information systems (HIS) via ABDM sandbox.",
    start_session: "Agree & Start Intake",
    back: "Back",
    continue: "Continue",
    finish: "Review & Submit",
    submit: "Submit Clinical History",
    review_title: "Review Your Answers",
    review_desc: "Please review all information before submitting to the doctor.",
    success_title: "History Submitted Successfully!",
    success_desc: "Please proceed to wait for the doctor. Your case reference is:",
    red_flag_alert: "CRITICAL ALERT: Please inform the receptionist or nursing staff immediately.",
    add: "Add",
    remove: "Remove",
    none_reported: "None reported",
    optional: "Optional",
    draft_saved: "Progress saved",
    edit: "Edit"
  },
  ta: {
    title: "மெடிகியோஸ்க் பதிவு",
    subtitle: "அலோபதி ஓபிடி சுய-பதிவு கியோஸ்க்",
    select_lang: "Select Language / மொழி தேர்வு",
    mode_selection: "சிகிச்சை முறையைத் தேர்ந்தெடுக்கவும்",
    allopathy: "அலோபதி (நவீன மருத்துவம்)",
    allopathy_desc: "பொதுவான சிகிச்சை, அறிகுறிகள் பரிசோதனை மற்றும் கண்டறியும் அறிக்கை.",
    ayurveda: "ஆயுர்வேதம் (ஆயுஷ்) - விரைவில்",
    ayurveda_desc: "பிரகிருதி மற்றும் அக்னி அடிப்படையிலான பாரம்பரிய முழுமையான சிகிச்சை.",
    patient_details: "நோயாளி பதிவு விவரங்கள்",
    full_name: "முழு பெயர்",
    age: "வயது",
    sex: "பாலினம்",
    male: "ஆண்",
    female: "பெண்",
    other: "இதர",
    pref_lang: "விருப்பமான மொழி",
    id_type: "அடையாள ஆவண வகை",
    id_value: "அடையாள ஆவண எண்",
    consent_title: "சம்மத அறிக்கை",
    consent_body: "எனது மருத்துவ வரலாற்றைப் பதிவு செய்யவும், சமர்ப்பிக்கப்பட்ட மருத்துவ ஆவணங்களைச் சரிபார்க்கவும், மேலும் எனது மருத்துவத் தகவல்களை மருத்துவமனை அமைப்புகளுடன் (HIS) ABDM வழியாகப் பகிரவும் நான் சம்மதிக்கிறேன்.",
    start_session: "சம்மதித்துத் தொடங்கவும்",
    back: "பின்னால்",
    continue: "தொடரவும்",
    finish: "மதிப்பாய்வு & சமர்ப்பிப்பு",
    submit: "மருத்துவ வரலாற்றைச் சமர்ப்பிக்கவும்",
    review_title: "உங்கள் பதில்களை மதிப்பாய்வு செய்யவும்",
    review_desc: "மருத்துவரிடம் சமர்ப்பிக்கும் முன் அனைத்து தகவல்களையும் சரிபார்க்கவும்.",
    success_title: "விவரங்கள் வெற்றிகரமாக சமர்ப்பிக்கப்பட்டன!",
    success_desc: "தயவுசெய்து மருத்துவருக்காக காத்திருக்கவும். உங்கள் வழக்கு எண்:",
    red_flag_alert: "முக்கிய எச்சரிக்கை: உடனடியாக அங்கிருக்கும் செவிலியர் அல்லது ஊழியர்களிடம் தெரிவிக்கவும்.",
    add: "சேர்",
    remove: "நீக்கு",
    none_reported: "விவரங்கள் இல்லை",
    optional: "விருப்பத்தேர்வு",
    draft_saved: "சேமிக்கப்பட்டது",
    edit: "திருத்து"
  }
};

interface Question {
  id: string;
  step: number;
  section: string;
  type: string;
  question_text: string;
  required: boolean;
  options?: { id: string; label: string }[];
  branching?: { depends_on_question_id: string; condition_value: any; action: string }[];
}

export default function App() {
  const [lang, setLang] = useState<"en" | "ta">("en");
  const t = UI_TRANSLATIONS[lang];

  // Application views: 'language' | 'intake' | 'questionnaire' | 'review' | 'success'
  const [view, setView] = useState<"language" | "intake" | "questionnaire" | "review" | "success">("language");
  const [mode, setMode] = useState<"ALLOPATHY" | "AYURVEDA">("ALLOPATHY");

  // Patient Registration Details
  const [patientDetails, setPatientDetails] = useState({
    patient_id: "P-" + Math.floor(100000 + Math.random() * 900000),
    name: "",
    age: "",
    sex: "Male",
    identifier_type: "demo_local" as "abha" | "demo_local",
    identifier_value: ""
  });

  // Session state
  const [sessionToken, setSessionToken] = useState<string | null>(null);
  const [sessionId, setSessionId] = useState<string | null>(null);
  const [redFlags, setRedFlags] = useState<any[]>([]);

  // Questionnaire questions and answers state
  const [questions, setQuestions] = useState<Question[]>([]);
  const [answers, setAnswers] = useState<Record<string, any>>({});
  const [currentStep, setCurrentStep] = useState(1);
  const [autosaveStatus, setAutosaveStatus] = useState<string>("");

  const backendUrl = "http://localhost:8000"; // fallback default

  // Fetch the data-driven questionnaire schema
  const fetchQuestionnaireSchema = async (selectedLang: string) => {
    try {
      const res = await fetch(`${backendUrl}/api/v1/questionnaire/schema?language=${selectedLang}`);
      if (res.ok) {
        const data = await res.json();
        setQuestions(data);
      }
    } catch (err) {
      console.error("Failed to load questionnaire schema:", err);
    }
  };

  // Trigger schema fetch whenever language changes
  useEffect(() => {
    fetchQuestionnaireSchema(lang);
  }, [lang]);

  // Recover draft session on mount if available in localStorage
  useEffect(() => {
    const savedSessionId = localStorage.getItem("medikiosk_session_id");
    const savedToken = localStorage.getItem("medikiosk_session_token");
    
    if (savedSessionId && savedToken) {
      const recoverSession = async () => {
        try {
          const res = await fetch(`${backendUrl}/api/v1/cases/${savedSessionId}/history`, {
            headers: {
              "Authorization": `Bearer ${savedToken}`
            }
          });
          if (res.ok) {
            const data = await res.json();
            setSessionId(savedSessionId);
            setSessionToken(savedToken);
            
            // Restore patient details
            setPatientDetails({
              patient_id: data.patient.patient_id,
              name: data.patient.name,
              age: String(data.patient.age),
              sex: data.patient.sex,
              identifier_type: data.patient.identifier_type,
              identifier_value: data.patient.identifier_value
            });
            
            // Restore language
            if (data.preferred_language === "Tamil" || data.preferred_language === "ta" || (data.patient && data.patient.preferred_language === "Tamil")) {
              setLang("ta");
            } else {
              setLang("en");
            }
            
            // Restore answers from draft_answers (if saved)
            if (data.draft_answers) {
              setAnswers(data.draft_answers);
            } else {
              setAnswers({
                chief_complaint: "",
                chief_complaint_details: "",
                hpi_onset: "",
                hpi_progression: "",
                hpi_severity: 0,
                hpi_location: "",
                hpi_character: "",
                pmh_conditions: [],
                pmh_details: "",
                psh_any: "no",
                psh_details: [],
                meds_any: "no",
                meds_details: [],
                allergies_any: "no",
                allergies_details: [],
                family_conditions: [],
                family_details: "",
                personal_smoking: "never",
                personal_alcohol: "never",
                personal_tobacco: "never",
                personal_diet: "veg",
                personal_sleep: "good",
                personal_exercise: "sedentary",
                personal_occupation: "",
                ros_symptoms: []
              });
            }
            
            setView("questionnaire");
            setCurrentStep(1);
          } else {
            localStorage.removeItem("medikiosk_session_id");
            localStorage.removeItem("medikiosk_session_token");
          }
        } catch (err) {
          console.error("Failed to recover draft session:", err);
        }
      };
      recoverSession();
    }
  }, []);

  // Check if a question is visible based on conditional branching logic
  const isQuestionVisible = (q: Question, currentAnswers: Record<string, any>): boolean => {
    if (!q.branching || q.branching.length === 0) return true;
    return q.branching.every(rule => {
      const triggerValue = currentAnswers[rule.depends_on_question_id];
      if (rule.action === "show") {
        return triggerValue === rule.condition_value;
      }
      if (rule.action === "hide") {
        return triggerValue !== rule.condition_value;
      }
      return true;
    });
  };

  // Get all currently visible questions for the current step
  const getVisibleQuestionsForStep = (stepNum: number, currentAnswers: Record<string, any>): Question[] => {
    return questions.filter(q => q.step === stepNum && isQuestionVisible(q, currentAnswers));
  };

  // Check if a step contains any visible questions. If not, we skip it.
  const stepHasVisibleQuestions = (stepNum: number, currentAnswers: Record<string, any>): boolean => {
    return getVisibleQuestionsForStep(stepNum, currentAnswers).length > 0;
  };

  // Start Patient Session
  const handleStartSession = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!patientDetails.name || !patientDetails.age || !patientDetails.identifier_value) {
      alert("Please fill in all registration fields.");
      return;
    }

    const payload = {
      patient_id: patientDetails.patient_id,
      name: patientDetails.name,
      age: parseInt(patientDetails.age),
      sex: patientDetails.sex,
      preferred_language: lang === "ta" ? "Tamil" : "English",
      identifier_type: patientDetails.identifier_type,
      identifier_value: patientDetails.identifier_value,
      consent_scope: ["history_capture", "document_processing"]
    };

    try {
      const res = await fetch(`${backendUrl}/api/v1/sessions/start`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });

      if (res.ok) {
        const data = await res.json();
        setSessionId(data.session_id);
        setSessionToken(data.token);
        
        // Save to localStorage for recovery
        localStorage.setItem("medikiosk_session_id", data.session_id);
        localStorage.setItem("medikiosk_session_token", data.token);
        
        // Retrieve initial answers if draft exists, otherwise empty
        setAnswers({
          chief_complaint: "",
          chief_complaint_details: "",
          hpi_onset: "",
          hpi_progression: "",
          hpi_severity: 0,
          hpi_location: "",
          hpi_character: "",
          pmh_conditions: [],
          pmh_details: "",
          psh_any: "no",
          psh_details: [],
          meds_any: "no",
          meds_details: [],
          allergies_any: "no",
          allergies_details: [],
          family_conditions: [],
          family_details: "",
          personal_smoking: "never",
          personal_alcohol: "never",
          personal_tobacco: "never",
          personal_diet: "veg",
          personal_sleep: "good",
          personal_exercise: "sedentary",
          personal_occupation: "",
          ros_symptoms: []
        });
        
        setView("questionnaire");
        setCurrentStep(1);
      } else {
        alert("Failed to initialize session. Please check connection.");
      }
    } catch (err) {
      alert("Backend connection error. Ensure backend is running.");
      console.error(err);
    }
  };

  // Autosave draft history
  const autosaveDraft = async (updatedAnswers: Record<string, any>) => {
    if (!sessionId || !sessionToken) return;
    setAutosaveStatus("saving...");
    try {
      const res = await fetch(`${backendUrl}/api/v1/cases/${sessionId}/history/draft`, {
        method: "PUT",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${sessionToken}`
        },
        body: JSON.stringify({
          answers: updatedAnswers,
          language: lang,
          input_mode: "touch"
        })
      });
      if (res.ok) {
        setAutosaveStatus("saved");
        setTimeout(() => setAutosaveStatus(""), 2000);
      }
    } catch (err) {
      console.error("Autosave draft failed:", err);
      setAutosaveStatus("failed");
    }
  };

  // Step validation
  const validateStep = (): boolean => {
    const stepVisibleQuestions = getVisibleQuestionsForStep(currentStep, answers);
    for (const q of stepVisibleQuestions) {
      if (q.required) {
        const val = answers[q.id];
        if (val === undefined || val === null || val === "" || (Array.isArray(val) && val.length === 0)) {
          return false;
        }
      }
    }
    return true;
  };

  // Navigation handlers with skip logic for hidden steps
  const handleNext = () => {
    if (!validateStep()) {
      alert(lang === "ta" ? "தயவுசெய்து தேவையான கேள்விகளுக்கு பதிலளிக்கவும்." : "Please answer all required questions.");
      return;
    }

    autosaveDraft(answers);

    let nextStep = currentStep + 1;
    while (nextStep <= 9 && !stepHasVisibleQuestions(nextStep, answers)) {
      nextStep++;
    }

    if (nextStep > 9) {
      setView("review");
    } else {
      setCurrentStep(nextStep);
    }
  };

  const handleBack = () => {
    let prevStep = currentStep - 1;
    while (prevStep >= 1 && !stepHasVisibleQuestions(prevStep, answers)) {
      prevStep--;
    }

    if (prevStep < 1) {
      setView("intake");
    } else {
      setCurrentStep(prevStep);
    }
  };

  // Submit complete clinical history
  const handleSubmitHistory = async () => {
    if (!sessionId || !sessionToken) return;

    try {
      const res = await fetch(`${backendUrl}/api/v1/cases/${sessionId}/history`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Authorization": `Bearer ${sessionToken}`
        },
        body: JSON.stringify({
          answers: answers,
          language: lang,
          input_mode: "touch"
        })
      });

      if (res.ok) {
        const updatedCase = await res.json();
        setRedFlags(updatedCase.red_flags || []);
        setView("success");
        // Clear localStorage on success
        localStorage.removeItem("medikiosk_session_id");
        localStorage.removeItem("medikiosk_session_token");
      } else {
        alert("Failed to submit questionnaire. Verify answers are valid.");
      }
    } catch (err) {
      alert("Submission error. Please try again.");
      console.error(err);
    }
  };

  // Answer updater helper
  const updateAnswer = (questionId: string, val: any) => {
    const updated = { ...answers, [questionId]: val };
    setAnswers(updated);
  };

  // Render generic questionnaire input types
  const renderQuestionInput = (q: Question) => {
    const value = answers[q.id];

    switch (q.type) {
      case "text":
        return (
          <textarea
            className="w-full h-32 p-4 text-xl border-2 border-slate-300 rounded-2xl focus:border-indigo-600 focus:outline-none bg-slate-50 transition-colors"
            placeholder="..."
            value={value || ""}
            onChange={(e) => updateAnswer(q.id, e.target.value)}
          />
        );

      case "select":
        return (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {q.options?.map((opt) => {
              const isSelected = value === opt.id;
              return (
                <button
                  key={opt.id}
                  type="button"
                  onClick={() => updateAnswer(q.id, opt.id)}
                  className={`w-full py-5 px-6 text-xl font-bold rounded-2xl border-4 text-left transition-all ${
                    isSelected
                      ? "bg-indigo-600 text-white border-indigo-700 shadow-lg scale-[1.02]"
                      : "bg-white text-slate-800 border-slate-200 hover:border-slate-300 shadow-sm"
                  }`}
                >
                  {opt.label}
                </button>
              );
            })}
          </div>
        );

      case "multiselect":
        const currentList = Array.isArray(value) ? value : [];
        return (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {q.options?.map((opt) => {
              const isSelected = currentList.includes(opt.id);
              return (
                <button
                  key={opt.id}
                  type="button"
                  onClick={() => {
                    if (opt.id === "none") {
                      updateAnswer(q.id, ["none"]);
                    } else {
                      let updated = isSelected
                        ? currentList.filter((item: string) => item !== opt.id)
                        : [...currentList.filter((item: string) => item !== "none"), opt.id];
                      updateAnswer(q.id, updated);
                    }
                  }}
                  className={`w-full py-5 px-6 text-xl font-bold rounded-2xl border-4 text-left transition-all ${
                    isSelected
                      ? "bg-indigo-600 text-white border-indigo-700 shadow-lg"
                      : "bg-white text-slate-800 border-slate-200 hover:border-slate-300 shadow-sm"
                  }`}
                >
                  <div className="flex justify-between items-center">
                    <span>{opt.label}</span>
                    <span className={`w-6 h-6 border-2 rounded-full flex items-center justify-center ${isSelected ? "border-white bg-indigo-500" : "border-slate-300"}`}>
                      {isSelected && <span className="w-3 h-3 bg-white rounded-full" />}
                    </span>
                  </div>
                </button>
              );
            })}
          </div>
        );

      case "scale":
        const score = typeof value === "number" ? value : 0;
        return (
          <div className="bg-slate-50 p-6 rounded-2xl border-2 border-slate-200">
            <div className="flex justify-between font-bold text-slate-700 text-lg mb-6">
              <span>0 (No Pain)</span>
              <span>10 (Severe Pain)</span>
            </div>
            <div className="grid grid-cols-11 gap-1 md:gap-2 mb-6">
              {Array.from({ length: 11 }, (_, i) => (
                <button
                  key={i}
                  type="button"
                  onClick={() => updateAnswer(q.id, i)}
                  className={`py-4 rounded-xl font-extrabold text-xl md:text-2xl border-2 transition-all ${
                    score === i
                      ? "bg-indigo-600 text-white border-indigo-700 scale-110 shadow-md"
                      : "bg-white text-slate-700 border-slate-200 hover:border-slate-300"
                  }`}
                >
                  {i}
                </button>
              ))}
            </div>
            <div className="text-center font-bold text-2xl text-indigo-700">
              {score} / 10
            </div>
          </div>
        );

      case "surgeries":
        const surgeries = Array.isArray(value) ? value : [];
        return (
          <div className="space-y-4">
            {surgeries.map((s: any, idx: number) => (
              <div key={idx} className="flex gap-4 p-4 bg-slate-50 border-2 border-slate-200 rounded-xl items-center justify-between">
                <div>
                  <h4 className="font-bold text-lg text-slate-800">{s.procedure} ({s.year || "N/A"})</h4>
                  {s.details && <p className="text-slate-600">{s.details}</p>}
                </div>
                <button
                  type="button"
                  onClick={() => {
                    const updated = surgeries.filter((_, i) => i !== idx);
                    updateAnswer(q.id, updated);
                  }}
                  className="p-2 text-rose-600 hover:bg-rose-50 rounded-xl"
                >
                  <Trash2 className="w-6 h-6" />
                </button>
              </div>
            ))}
            <SurgeryForm 
              onAdd={(item) => {
                updateAnswer(q.id, [...surgeries, item]);
              }} 
              lang={lang} 
              t={t}
            />
          </div>
        );

      case "medications":
        const meds = Array.isArray(value) ? value : [];
        return (
          <div className="space-y-4">
            {meds.map((m: any, idx: number) => (
              <div key={idx} className="flex gap-4 p-4 bg-slate-50 border-2 border-slate-200 rounded-xl items-center justify-between">
                <div>
                  <h4 className="font-bold text-lg text-slate-800">{m.name} - {m.dose} ({m.frequency})</h4>
                  {m.duration && <p className="text-slate-600">Duration: {m.duration}</p>}
                </div>
                <button
                  type="button"
                  onClick={() => {
                    const updated = meds.filter((_, i) => i !== idx);
                    updateAnswer(q.id, updated);
                  }}
                  className="p-2 text-rose-600 hover:bg-rose-50 rounded-xl"
                >
                  <Trash2 className="w-6 h-6" />
                </button>
              </div>
            ))}
            <MedicationForm 
              onAdd={(item) => {
                updateAnswer(q.id, [...meds, item]);
              }} 
              lang={lang} 
              t={t}
            />
          </div>
        );

      case "allergies":
        const allergies = Array.isArray(value) ? value : [];
        return (
          <div className="space-y-4">
            {allergies.map((a: any, idx: number) => (
              <div key={idx} className="flex gap-4 p-4 bg-slate-50 border-2 border-slate-200 rounded-xl items-center justify-between">
                <div>
                  <h4 className="font-bold text-lg text-slate-800">{a.allergy}</h4>
                  {a.reaction && <p className="text-slate-600">Reaction: {a.reaction}</p>}
                </div>
                <button
                  type="button"
                  onClick={() => {
                    const updated = allergies.filter((_, i) => i !== idx);
                    updateAnswer(q.id, updated);
                  }}
                  className="p-2 text-rose-600 hover:bg-rose-50 rounded-xl"
                >
                  <Trash2 className="w-6 h-6" />
                </button>
              </div>
            ))}
            <AllergyForm 
              onAdd={(item) => {
                updateAnswer(q.id, [...allergies, item]);
              }} 
              lang={lang} 
              t={t}
            />
          </div>
        );

      default:
        return null;
    }
  };

  return (
    <div className="min-h-screen bg-slate-900 text-slate-100 flex flex-col font-sans">
      {/* Header bar */}
      <header className="bg-slate-800 border-b border-slate-700 px-6 py-4 shadow-md flex justify-between items-center">
        <div className="flex items-center gap-3">
          <div className="bg-indigo-600 p-2.5 rounded-xl shadow-lg shadow-indigo-600/20">
            <Heart className="w-7 h-7 text-white animate-pulse" />
          </div>
          <div>
            <h1 className="font-extrabold text-xl tracking-tight text-white">{t.title}</h1>
            <p className="text-xs text-slate-400 font-medium">{t.subtitle}</p>
          </div>
        </div>
        <div className="flex items-center gap-4">
          {autosaveStatus && (
            <span className="text-xs font-semibold text-slate-400 bg-slate-700 px-3 py-1 rounded-full animate-pulse">
              {t.draft_saved}
            </span>
          )}
          {view === "questionnaire" && (
            <div className="bg-slate-700/50 border border-slate-600/50 px-4 py-1.5 rounded-xl text-sm font-bold text-slate-300">
              Step {currentStep} of 9
            </div>
          )}
        </div>
      </header>

      {/* Main body */}
      <main className="flex-1 max-w-4xl w-full mx-auto p-4 md:p-8 flex flex-col justify-center">
        {/* Language Selection view */}
        {view === "language" && (
          <div className="bg-slate-800 rounded-3xl p-8 border border-slate-700 shadow-2xl text-center space-y-8">
            <div className="space-y-3">
              <h2 className="text-3xl font-extrabold text-white">{t.select_lang}</h2>
              <p className="text-slate-400 text-lg">Please select a language to begin the clinical registration / தொடங்குவதற்கு மொழியைத் தேர்ந்தெடுக்கவும்.</p>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-6">
              <button
                type="button"
                onClick={() => {
                  setLang("en");
                  setView("intake");
                }}
                className="py-6 px-8 bg-slate-700 hover:bg-indigo-600 text-white rounded-2xl font-black text-2xl border-4 border-slate-600 hover:border-indigo-500 shadow-lg hover:shadow-indigo-600/20 transition-all scale-100 hover:scale-[1.03]"
              >
                English
              </button>
              <button
                type="button"
                onClick={() => {
                  setLang("ta");
                  setView("intake");
                }}
                className="py-6 px-8 bg-slate-700 hover:bg-indigo-600 text-white rounded-2xl font-black text-2xl border-4 border-slate-600 hover:border-indigo-500 shadow-lg hover:shadow-indigo-600/20 transition-all scale-100 hover:scale-[1.03]"
              >
                தமிழ்
              </button>
            </div>
          </div>
        )}

        {/* Intake screen */}
        {view === "intake" && (
          <div className="bg-slate-800 rounded-3xl p-6 md:p-8 border border-slate-700 shadow-2xl space-y-8">
            {/* Mode selection card */}
            <div className="space-y-4">
              <h3 className="text-2xl font-bold text-white tracking-tight">{t.mode_selection}</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <button
                  type="button"
                  onClick={() => setMode("ALLOPATHY")}
                  className={`p-6 rounded-2xl border-4 text-left transition-all ${
                    mode === "ALLOPATHY"
                      ? "bg-indigo-950/60 border-indigo-600 text-white shadow-xl shadow-indigo-600/10"
                      : "bg-slate-750 border-slate-700 text-slate-400"
                  }`}
                >
                  <div className="flex items-center gap-3 mb-2">
                    <Activity className={`w-6 h-6 ${mode === "ALLOPATHY" ? "text-indigo-500" : "text-slate-500"}`} />
                    <span className="font-extrabold text-xl">{t.allopathy}</span>
                  </div>
                  <p className="text-sm font-medium">{t.allopathy_desc}</p>
                </button>
                <div className="p-6 rounded-2xl border-4 border-slate-750 bg-slate-800/40 text-slate-500 opacity-60">
                  <div className="flex items-center gap-3 mb-2">
                    <Settings className="w-6 h-6 text-slate-600" />
                    <span className="font-extrabold text-xl">{t.ayurveda}</span>
                  </div>
                  <p className="text-sm font-medium">{t.ayurveda_desc}</p>
                </div>
              </div>
            </div>

            {/* Registration details form */}
            <form onSubmit={handleStartSession} className="space-y-6">
              <div className="border-t border-slate-700 pt-6">
                <h3 className="text-2xl font-bold text-white mb-6 tracking-tight flex items-center gap-2">
                  <User className="w-6 h-6 text-indigo-500" />
                  {t.patient_details}
                </h3>
                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  <div>
                    <label className="block text-sm font-bold text-slate-350 mb-2">{t.full_name}</label>
                    <input
                      type="text"
                      className="w-full bg-slate-900 border-2 border-slate-700 rounded-xl px-4 py-3 text-lg font-bold focus:border-indigo-500 focus:outline-none text-white"
                      value={patientDetails.name}
                      onChange={(e) => setPatientDetails({ ...patientDetails, name: e.target.value })}
                      required
                    />
                  </div>
                  <div className="grid grid-cols-2 gap-4">
                    <div>
                      <label className="block text-sm font-bold text-slate-350 mb-2">{t.age}</label>
                      <input
                        type="number"
                        className="w-full bg-slate-900 border-2 border-slate-700 rounded-xl px-4 py-3 text-lg font-bold focus:border-indigo-500 focus:outline-none text-white"
                        value={patientDetails.age}
                        onChange={(e) => setPatientDetails({ ...patientDetails, age: e.target.value })}
                        required
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-bold text-slate-350 mb-2">{t.sex}</label>
                      <select
                        className="w-full bg-slate-900 border-2 border-slate-700 rounded-xl px-4 py-3.5 text-lg font-bold focus:border-indigo-500 focus:outline-none text-white"
                        value={patientDetails.sex}
                        onChange={(e) => setPatientDetails({ ...patientDetails, sex: e.target.value })}
                      >
                        <option value="Male">{t.male}</option>
                        <option value="Female">{t.female}</option>
                        <option value="Other">{t.other}</option>
                      </select>
                    </div>
                  </div>
                  <div>
                    <label className="block text-sm font-bold text-slate-350 mb-2">{t.id_type}</label>
                    <select
                      className="w-full bg-slate-900 border-2 border-slate-700 rounded-xl px-4 py-3.5 text-lg font-bold focus:border-indigo-500 focus:outline-none text-white"
                      value={patientDetails.identifier_type}
                      onChange={(e) => setPatientDetails({ ...patientDetails, identifier_type: e.target.value as any })}
                    >
                      <option value="demo_local">Local Demographic Reg ID</option>
                      <option value="abha">ABHA Card ID</option>
                    </select>
                  </div>
                  <div>
                    <label className="block text-sm font-bold text-slate-350 mb-2">{t.id_value}</label>
                    <input
                      type="text"
                      className="w-full bg-slate-900 border-2 border-slate-700 rounded-xl px-4 py-3 text-lg font-bold focus:border-indigo-500 focus:outline-none text-white"
                      value={patientDetails.identifier_value}
                      placeholder={patientDetails.identifier_type === "abha" ? "12-3456-7890-1234" : "L-12345"}
                      onChange={(e) => setPatientDetails({ ...patientDetails, identifier_value: e.target.value })}
                      required
                    />
                  </div>
                </div>
              </div>

              {/* Consent screen card */}
              <div className="bg-slate-900 border border-slate-700/50 p-6 rounded-2xl space-y-4">
                <div className="flex items-center gap-2 text-emerald-500 font-extrabold text-lg">
                  <ShieldCheck className="w-6 h-6 animate-pulse" />
                  <h4>{t.consent_title}</h4>
                </div>
                <p className="text-sm font-medium leading-relaxed text-slate-400">
                  {t.consent_body}
                </p>
              </div>

              <div className="flex gap-4">
                <button
                  type="button"
                  onClick={() => setView("language")}
                  className="py-4 px-6 bg-slate-700 hover:bg-slate-650 text-slate-200 rounded-2xl font-bold text-lg border-2 border-slate-650 transition-all flex items-center gap-2"
                >
                  <ChevronLeft className="w-5 h-5" /> {t.back}
                </button>
                <button
                  type="submit"
                  className="flex-1 py-4 px-8 bg-indigo-600 hover:bg-indigo-500 text-white rounded-2xl font-black text-xl shadow-lg shadow-indigo-600/10 hover:shadow-indigo-600/20 transition-all flex items-center justify-center gap-2"
                >
                  {t.start_session} <ChevronRight className="w-6 h-6" />
                </button>
              </div>
            </form>
          </div>
        )}

        {/* Wizard Questionnaire view */}
        {view === "questionnaire" && (
          <div className="bg-slate-800 rounded-3xl p-6 md:p-8 border border-slate-700 shadow-2xl flex flex-col space-y-6 min-h-[500px]">
            {/* Progress bar */}
            <div className="space-y-2">
              <div className="flex justify-between text-sm font-bold text-slate-400">
                <span>Clinical History Intake</span>
                <span>{Math.round((currentStep / 9) * 100)}% Complete</span>
              </div>
              <div className="w-full h-3.5 bg-slate-700 rounded-full overflow-hidden">
                <div 
                  className="h-full bg-indigo-600 rounded-full transition-all duration-500" 
                  style={{ width: `${(currentStep / 9) * 100}%` }}
                />
              </div>
            </div>

            {/* Questions area */}
            <div className="flex-1 space-y-8 py-4">
              {getVisibleQuestionsForStep(currentStep, answers).map((q) => (
                <div key={q.id} className="space-y-4">
                  <h3 className="text-2xl md:text-3xl font-extrabold text-white leading-tight">
                    {q.question_text}
                    {q.required && <span className="text-indigo-500 ml-1.5">*</span>}
                    {!q.required && <span className="text-slate-500 text-sm ml-2 font-medium">({t.optional})</span>}
                  </h3>
                  <div>{renderQuestionInput(q)}</div>
                </div>
              ))}
            </div>

            {/* Wizard Navigation */}
            <div className="flex gap-4 border-t border-slate-700 pt-6">
              <button
                type="button"
                onClick={handleBack}
                className="py-4 px-6 bg-slate-700 hover:bg-slate-650 text-slate-200 rounded-2xl font-bold text-lg border-2 border-slate-650 transition-all flex items-center gap-2"
              >
                <ChevronLeft className="w-5 h-5" /> {t.back}
              </button>
              <button
                type="button"
                onClick={handleNext}
                className="flex-1 py-4 px-8 bg-indigo-600 hover:bg-indigo-500 text-white rounded-2xl font-black text-xl shadow-lg shadow-indigo-600/10 hover:shadow-indigo-600/20 transition-all flex items-center justify-center gap-2"
              >
                {currentStep === 9 ? t.finish : t.continue} <ChevronRight className="w-6 h-6" />
              </button>
            </div>
          </div>
        )}

        {/* Review step */}
        {view === "review" && (
          <div className="bg-slate-800 rounded-3xl p-6 md:p-8 border border-slate-700 shadow-2xl space-y-6 max-h-[85vh] overflow-y-auto">
            <div className="space-y-2 border-b border-slate-700 pb-4">
              <h2 className="text-3xl font-extrabold text-white tracking-tight">{t.review_title}</h2>
              <p className="text-slate-400 font-medium">{t.review_desc}</p>
            </div>

            <div className="space-y-6 divide-y divide-slate-700">
              {questions.map((q) => {
                // Show only answered questions or visible ones
                const value = answers[q.id];
                if (!isQuestionVisible(q, answers) || value === undefined || value === null || value === "" || (Array.isArray(value) && value.length === 0)) {
                  return null;
                }

                return (
                  <div key={q.id} className="pt-4 flex justify-between items-start gap-4">
                    <div className="space-y-1.5">
                      <span className="text-xs font-bold uppercase tracking-wider text-slate-400 bg-slate-700/50 px-2.5 py-1 rounded-md">
                        {q.section.replace(/_/g, " ")}
                      </span>
                      <h4 className="font-bold text-lg text-white">{q.question_text}</h4>
                      <div className="text-slate-300 font-semibold bg-slate-900/40 p-3 rounded-xl border border-slate-750/30">
                        {renderReviewValue(q, value)}
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={() => {
                        setCurrentStep(q.step);
                        setView("questionnaire");
                      }}
                      className="text-indigo-400 hover:text-indigo-300 font-extrabold text-sm flex items-center gap-1.5 hover:underline"
                    >
                      {t.edit}
                    </button>
                  </div>
                );
              })}
            </div>

            <div className="flex gap-4 border-t border-slate-700 pt-6">
              <button
                type="button"
                onClick={() => {
                  setCurrentStep(9);
                  setView("questionnaire");
                }}
                className="py-4 px-6 bg-slate-700 hover:bg-slate-650 text-slate-200 rounded-2xl font-bold text-lg border-2 border-slate-650 transition-all flex items-center gap-2"
              >
                <ChevronLeft className="w-5 h-5" /> {t.back}
              </button>
              <button
                type="button"
                onClick={handleSubmitHistory}
                className="flex-1 py-4 px-8 bg-emerald-600 hover:bg-emerald-500 text-white rounded-2xl font-black text-xl shadow-lg shadow-emerald-600/10 hover:shadow-emerald-600/20 transition-all flex items-center justify-center gap-2"
              >
                <CheckCircle className="w-6 h-6" /> {t.submit}
              </button>
            </div>
          </div>
        )}

        {/* Success screen & red flag alert */}
        {view === "success" && (
          <div className="bg-slate-800 rounded-3xl p-8 border border-slate-700 shadow-2xl text-center space-y-8">
            <div className="flex justify-center">
              <div className="bg-emerald-500/10 p-5 rounded-full border border-emerald-500/20">
                <CheckCircle className="w-20 h-20 text-emerald-500" />
              </div>
            </div>

            <div className="space-y-3">
              <h2 className="text-3xl font-extrabold text-white">{t.success_title}</h2>
              <p className="text-slate-400 text-lg">{t.success_desc}</p>
              <p className="text-2xl font-black text-indigo-400 tracking-wider font-mono select-all">
                {sessionId}
              </p>
            </div>

            {/* Safety alert if red flags are triggered */}
            {redFlags.length > 0 && (
              <div className="bg-rose-950/60 border-2 border-rose-500/40 p-6 rounded-2xl text-left space-y-3 animate-pulse shadow-lg shadow-rose-600/10">
                <div className="flex items-center gap-2.5 text-rose-500 font-black text-lg">
                  <AlertTriangle className="w-6 h-6" />
                  <h4>{t.red_flag_alert}</h4>
                </div>
                <div className="space-y-2 text-rose-300 font-medium">
                  {redFlags.map((flag, i) => (
                    <p key={i}>• {flag.detail}</p>
                  ))}
                </div>
              </div>
            )}

            <button
              type="button"
              onClick={() => {
                // Reset states for the next session
                setSessionToken(null);
                setSessionId(null);
                setAnswers({});
                setRedFlags([]);
                localStorage.removeItem("medikiosk_session_id");
                localStorage.removeItem("medikiosk_session_token");
                setView("language");
              }}
              className="py-4 px-8 bg-slate-700 hover:bg-slate-650 text-white rounded-2xl font-bold text-lg transition-all"
            >
              Start New Registration
            </button>
          </div>
        )}
      </main>
    </div>
  );
}

// Helpers to render answers nicely on the Review screen
function renderReviewValue(q: Question, value: any) {
  if (q.type === "surgeries" && Array.isArray(value)) {
    return value.length > 0 ? (
      <ul className="list-disc pl-5 space-y-1">
        {value.map((s, idx) => (
          <li key={idx}>
            <span className="font-bold">{s.procedure}</span> ({s.year || "N/A"}) {s.details && `- ${s.details}`}
          </li>
        ))}
      </ul>
    ) : "None reported";
  }

  if (q.type === "medications" && Array.isArray(value)) {
    return value.length > 0 ? (
      <ul className="list-disc pl-5 space-y-1">
        {value.map((m, idx) => (
          <li key={idx}>
            <span className="font-bold">{m.name}</span> - {m.dose} ({m.frequency}) {m.duration && `for ${m.duration}`}
          </li>
        ))}
      </ul>
    ) : "None reported";
  }

  if (q.type === "allergies" && Array.isArray(value)) {
    return value.length > 0 ? (
      <ul className="list-disc pl-5 space-y-1">
        {value.map((a, idx) => (
          <li key={idx}>
            <span className="font-bold">{a.allergy}</span>: {a.reaction || "N/A"}
          </li>
        ))}
      </ul>
    ) : "None reported";
  }

  if (Array.isArray(value)) {
    // Map list of IDs to their labels
    const labels = value.map(id => {
      const opt = q.options?.find(o => o.id === id);
      return opt ? opt.label : id;
    });
    return labels.join(", ");
  }

  if (q.type === "select") {
    const opt = q.options?.find(o => o.id === value);
    return opt ? opt.label : String(value);
  }

  return String(value);
}

// Subcomponents for adding lists dynamically on touchscreens
function SurgeryForm({ onAdd, lang, t }: { onAdd: (item: any) => void; lang: string; t: any }) {
  const [procedure, setProcedure] = useState("");
  const [year, setYear] = useState("");
  const [details, setDetails] = useState("");

  const handleAdd = () => {
    if (!procedure) return;
    onAdd({ procedure, year, details });
    setProcedure("");
    setYear("");
    setDetails("");
  };

  return (
    <div className="bg-slate-750 p-4 border border-slate-700 rounded-2xl grid grid-cols-1 md:grid-cols-3 gap-4">
      <input
        type="text"
        placeholder={lang === "ta" ? "அறுவைசிகிச்சை பெயர்" : "Surgery / Procedure name"}
        className="bg-slate-900 border border-slate-700 px-4 py-2 text-md rounded-xl focus:border-indigo-500 focus:outline-none"
        value={procedure}
        onChange={(e) => setProcedure(e.target.value)}
      />
      <input
        type="text"
        placeholder={lang === "ta" ? "வருடம்" : "Year"}
        className="bg-slate-900 border border-slate-700 px-4 py-2 text-md rounded-xl focus:border-indigo-500 focus:outline-none"
        value={year}
        onChange={(e) => setYear(e.target.value)}
      />
      <div className="flex gap-2">
        <input
          type="text"
          placeholder={lang === "ta" ? "விவரங்கள்" : "Additional details"}
          className="flex-1 bg-slate-900 border border-slate-700 px-4 py-2 text-md rounded-xl focus:border-indigo-500 focus:outline-none"
          value={details}
          onChange={(e) => setDetails(e.target.value)}
        />
        <button
          type="button"
          onClick={handleAdd}
          className="bg-indigo-600 hover:bg-indigo-500 px-4 py-2 rounded-xl text-white font-bold flex items-center gap-1.5"
        >
          <Plus className="w-5 h-5" /> {t.add}
        </button>
      </div>
    </div>
  );
}

function MedicationForm({ onAdd, lang, t }: { onAdd: (item: any) => void; lang: string; t: any }) {
  const [name, setName] = useState("");
  const [dose, setDose] = useState("");
  const [frequency, setFrequency] = useState("once daily");
  const [duration, setDuration] = useState("");

  const handleAdd = () => {
    if (!name || !dose) return;
    onAdd({ name, dose, frequency, duration });
    setName("");
    setDose("");
    setFrequency("once daily");
    setDuration("");
  };

  return (
    <div className="bg-slate-750 p-4 border border-slate-700 rounded-2xl grid grid-cols-1 md:grid-cols-4 gap-4">
      <input
        type="text"
        placeholder={lang === "ta" ? "மருந்து பெயர்" : "Medicine name"}
        className="bg-slate-900 border border-slate-700 px-4 py-2 text-md rounded-xl focus:border-indigo-500 focus:outline-none"
        value={name}
        onChange={(e) => setName(e.target.value)}
      />
      <input
        type="text"
        placeholder={lang === "ta" ? "அளவு (எ.கா. 500mg)" : "Dose (e.g. 5 mg / 500 mg)"}
        className="bg-slate-900 border border-slate-700 px-4 py-2 text-md rounded-xl focus:border-indigo-500 focus:outline-none"
        value={dose}
        onChange={(e) => setDose(e.target.value)}
      />
      <select
        className="bg-slate-900 border border-slate-700 px-3 py-2 text-md rounded-xl focus:border-indigo-500 focus:outline-none text-white"
        value={frequency}
        onChange={(e) => setFrequency(e.target.value)}
      >
        <option value="once daily">Once daily (1-0-0)</option>
        <option value="twice daily">Twice daily (1-0-1)</option>
        <option value="thrice daily">Three times daily (1-1-1)</option>
        <option value="as needed">As needed (SOS)</option>
      </select>
      <div className="flex gap-2">
        <input
          type="text"
          placeholder={lang === "ta" ? "கால அளவு (எ.கா. 5 நாட்கள்)" : "Duration (e.g. 5 days / ongoing)"}
          className="flex-1 bg-slate-900 border border-slate-700 px-4 py-2 text-md rounded-xl focus:border-indigo-500 focus:outline-none"
          value={duration}
          onChange={(e) => setDuration(e.target.value)}
        />
        <button
          type="button"
          onClick={handleAdd}
          className="bg-indigo-600 hover:bg-indigo-500 px-4 py-2 rounded-xl text-white font-bold flex items-center gap-1.5"
        >
          <Plus className="w-5 h-5" /> {t.add}
        </button>
      </div>
    </div>
  );
}

function AllergyForm({ onAdd, lang, t }: { onAdd: (item: any) => void; lang: string; t: any }) {
  const [allergy, setAllergy] = useState("");
  const [reaction, setReaction] = useState("");

  const handleAdd = () => {
    if (!allergy) return;
    onAdd({ allergy, reaction });
    setAllergy("");
    setReaction("");
  };

  return (
    <div className="bg-slate-750 p-4 border border-slate-700 rounded-2xl grid grid-cols-1 md:grid-cols-2 gap-4">
      <input
        type="text"
        placeholder={lang === "ta" ? "ஒவ்வாமை பொருள் (எ.கா. பென்சிலின்)" : "Allergy name (e.g., Penicillin, Peanuts)"}
        className="bg-slate-900 border border-slate-700 px-4 py-2 text-md rounded-xl focus:border-indigo-500 focus:outline-none"
        value={allergy}
        onChange={(e) => setAllergy(e.target.value)}
      />
      <div className="flex gap-2">
        <input
          type="text"
          placeholder={lang === "ta" ? "பாதிப்புகள் / அறிகுறிகள்" : "Reaction details (e.g., skin rash, swelling)"}
          className="flex-1 bg-slate-900 border border-slate-700 px-4 py-2 text-md rounded-xl focus:border-indigo-500 focus:outline-none"
          value={reaction}
          onChange={(e) => setReaction(e.target.value)}
        />
        <button
          type="button"
          onClick={handleAdd}
          className="bg-indigo-600 hover:bg-indigo-500 px-4 py-2 rounded-xl text-white font-bold flex items-center gap-1.5"
        >
          <Plus className="w-5 h-5" /> {t.add}
        </button>
      </div>
    </div>
  );
}
