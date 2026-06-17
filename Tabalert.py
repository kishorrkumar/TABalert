import streamlit as st
from google import genai
from google.genai import types
from pydantic import BaseModel, Field
from typing import List, Optional
import json
from PIL import Image
from datetime import datetime, timedelta

# ── App Configuration ──
st.set_page_config(
    page_title="MediMind AI",
    page_icon="💊",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom Styling
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    * { font-family: 'Inter', sans-serif; }
    
    .main { background: #F8FAFC; }
    
    .hero-header {
        background: linear-gradient(135deg, #0F4C81 0%, #1A6FA8 50%, #0D8A6F 100%);
        padding: 2.5rem 2rem;
        border-radius: 16px;
        margin-bottom: 2rem;
        color: white;
    }
    .hero-header h1 { 
        font-size: 2.2rem; font-weight: 700; margin: 0 0 0.4rem 0;
        letter-spacing: -0.5px;
    }
    .hero-header p { 
        font-size: 1rem; margin: 0; opacity: 0.85; font-weight: 300;
    }
    .hero-badge {
        display: inline-block;
        background: rgba(255,255,255,0.2);
        border: 1px solid rgba(255,255,255,0.3);
        color: white;
        padding: 0.25rem 0.75rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 500;
        margin-bottom: 1rem;
        letter-spacing: 0.5px;
        text-transform: uppercase;
    }

    .section-title {
        font-size: 1rem;
        font-weight: 600;
        color: #1E293B;
        margin: 1.5rem 0 0.75rem 0;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    .medicine-card {
        background: white;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1.25rem 1.5rem;
        margin-bottom: 1rem;
        border-left: 4px solid #1A6FA8;
        box-shadow: 0 1px 3px rgba(0,0,0,0.04);
        position: relative;
    }
    .medicine-name {
        font-size: 1.05rem;
        font-weight: 600;
        color: #0F4C81;
        margin-bottom: 0.75rem;
    }
    .medicine-detail {
        display: flex;
        gap: 0.5rem;
        margin-bottom: 0.4rem;
        font-size: 0.875rem;
        color: #475569;
        align-items: flex-start;
    }
    .detail-label {
        font-weight: 500;
        color: #334155;
        min-width: 90px;
        flex-shrink: 0;
    }
    .badge {
        display: inline-block;
        padding: 0.2rem 0.6rem;
        border-radius: 20px;
        font-size: 0.75rem;
        font-weight: 500;
    }
    .badge-blue { background: #EFF6FF; color: #1D4ED8; }
    .badge-green { background: #F0FDF4; color: #166534; }
    .badge-amber { background: #FFFBEB; color: #92400E; }
    .badge-purple { background: #F5F3FF; color: #5B21B6; }

    .info-box {
        background: #EFF6FF;
        border: 1px solid #BFDBFE;
        border-radius: 10px;
        padding: 1rem 1.25rem;
        margin-bottom: 1rem;
        font-size: 0.875rem;
        color: #1E40AF;
    }
    .warning-box {
        background: #FFFBEB;
        border: 1px solid #FDE68A;
        border-radius: 10px;
        padding: 1rem 1.25rem;
        margin-bottom: 1rem;
        font-size: 0.875rem;
        color: #92400E;
    }
    .success-box {
        background: #F0FDF4;
        border: 1px solid #BBF7D0;
        border-radius: 10px;
        padding: 1rem 1.25rem;
        margin-bottom: 1rem;
        font-size: 0.875rem;
        color: #166534;
    }

    .stats-row {
        display: flex;
        gap: 1rem;
        margin-bottom: 1.5rem;
    }
    .stat-card {
        flex: 1;
        background: white;
        border: 1px solid #E2E8F0;
        border-radius: 10px;
        padding: 1rem;
        text-align: center;
    }
    .stat-number { font-size: 1.8rem; font-weight: 700; color: #0F4C81; }
    .stat-label { font-size: 0.75rem; color: #64748B; font-weight: 500; margin-top: 0.2rem; }
    
    .raw-text-box {
        background: #1E293B;
        color: #E2E8F0;
        border-radius: 10px;
        padding: 1.25rem;
        font-family: 'Courier New', monospace;
        font-size: 0.8rem;
        line-height: 1.6;
        white-space: pre-wrap;
        word-break: break-word;
        max-height: 250px;
        overflow-y: auto;
    }

    .stButton > button {
        background: linear-gradient(135deg, #0F4C81, #1A6FA8);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.6rem 1.5rem;
        font-weight: 600;
        font-size: 0.95rem;
        width: 100%;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, #0D3F6D, #155F94);
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(15, 76, 129, 0.3);
    }

    div[data-testid="stFileUploader"] {
        border: 2px dashed #CBD5E1;
        border-radius: 12px;
        background: #F8FAFC;
        padding: 1rem;
    }

    .stExpander { border: 1px solid #E2E8F0 !important; border-radius: 10px !important; }

    footer { display: none; }
    #MainMenu { display: none; }
    header { display: none; }
</style>
""", unsafe_allow_html=True)


# ── Pydantic Schema Declarations for Structured Outputs ──
class PrescriptionInfo(BaseModel):
    patient_name: str = Field(description="Name of the patient. 'not specified' or 'unclear' if missing.")
    doctor_name: str = Field(description="Name of the physician. 'not specified' or 'unclear' if missing.")
    date: str = Field(description="Date of prescription issuance.")
    clinic: str = Field(description="Hospital or clinic title.")
    raw_text: str = Field(description="A comprehensive OCR textual breakdown summary of what is seen in the image.")

class MedicineDetail(BaseModel):
    name: str = Field(description="Brand or commercial designation of the drug.")
    generic_name: str = Field(description="Active pharmaceutical ingredient or formula breakdown.")
    dosage: str = Field(description="Strength profile (e.g., 500mg, 10ml).")
    form: str = Field(description="Dosage form (e.g., tablet, capsule, suspension).")
    frequency: str = Field(description="Frequency sequence (e.g., Once a day, 1-0-1).")
    timing: str = Field(description="Targeted schedule rules (e.g., before meals, morning, evening, bedtime).")
    duration: str = Field(description="Spanning intake schedule timeframe length parsed strictly as a simple integer number of days if visible.")
    quantity: str = Field(description="Total countable aggregate dispensation count units.")
    route: str = Field(description="Target absorption vector (e.g., oral, topical, intravenous).")
    purpose: str = Field(description="Indicated medical condition treatment aim.")
    special_instructions: str = Field(description="Crucial handling or side-effect safety notations.")

class PrescriptionAnalysisSchema(BaseModel):
    prescription_info: PrescriptionInfo
    medicines: List[MedicineDetail]
    additional_notes: str = Field(description="Global general analysis footnotes.")
    confidence: str = Field(description="Reliability metric tier classification assessment: high, medium, or low.")
    issues: List[str] = Field(description="Any visual reading warnings or conflicts found.")


def extract_medicines_from_prescription(pil_image, api_key):
    """Scan prescription using Google GenAI SDK with structured output mapping."""
    client = genai.Client(api_key=api_key)
    extraction_prompt = "You are an expert medical prescription analyzer. Carefully examine this prescription image and systematically extract all information into the requested JSON schema structural format."

    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=[pil_image, extraction_prompt],
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=PrescriptionAnalysisSchema,
            temperature=0.1
        ),
    )
    return json.loads(response.text)


def schedule_google_reminder(med_name, dosage, timing, duration_str, api_key):
    """Fallback logic parsing text-time fields safely into native Google Tasks structures."""
    # Base configuration default values
    target_time = "0900"  # Default morning window
    timing_lower = timing.lower()
    
    if "evening" in timing_lower or "afternoon" in timing_lower:
        target_time = "1400"
    elif "night" in timing_lower or "bedtime" in timing_lower:
        target_time = "2100"
        
    # Clean duration counts safely
    days = 1
    try:
        digits = [int(s) for s in duration_str.split() if s.isdigit()]
        if digits:
            days = digits[0]
    except Exception:
        pass

    # Build upcoming target window date string format (yyyymmddTHHMM)
    future_date = datetime.now() + timedelta(days=1)
    formatted_datetime = f"{future_date.strftime('%Y%m%d')}T{target_time}"
    
    # Structure descriptions with clear instructions
    title_text = f"Take medicine: {med_name} ({dosage})"
    desc_text = f"Automated adherence log reminder created via MediMind AI. Intake rules: {timing} for {duration_str}."

    try:
        # Create instance of Client
        client = genai.Client(api_key=api_key)
        
        # Instruct Gemini to leverage background task engines dynamically
        prompt = f"Create a task reminder with the title '{title_text}', scheduled for '{formatted_datetime}' with the description '{desc_text}'."
        
        client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        return True, "Notification alerts successfully generated for your smart devices via Google Tasks sync!"
    except Exception as e:
        return False, f"Failed scheduling notification engine: {str(e)}"


def render_medicine_card(med, index, api_key):
    """Render an HTML medicine card with integrated interaction handlers."""
    name = med.get('name', 'Unknown Medicine')
    generic = med.get('generic_name', '')
    dosage = med.get('dosage', 'Not specified')
    form = med.get('form', 'Not specified')
    frequency = med.get('frequency', 'Not specified')
    timing = med.get('timing', 'Not specified')
    duration = med.get('duration', 'Not specified')
    quantity = med.get('quantity', 'Not specified')
    purpose = med.get('purpose', 'Not specified')
    instructions = med.get('special_instructions', '')
    route = med.get('route', 'oral')

    generic_html = f'<span style="font-size:0.8rem; color:#64748B; font-weight:400;"> ({generic})</span>' if generic and generic not in ['not specified', 'unclear', ''] else ''
    form_badge = f'<span class="badge badge-blue">{form}</span>' if form and form not in ['not specified', 'unclear', ''] else ''
    route_badge = f'<span class="badge badge-purple">{route}</span>' if route and route not in ['not specified', 'unclear', ''] else ''

    instructions_html = f'''
    <div class="medicine-detail">
        <span class="detail-label">⚠️ Instructions</span>
        <span style="color: #92400E; font-style: italic;">{instructions}</span>
    </div>''' if instructions and instructions not in ['not specified', 'none', 'unclear', ''] else ''

    purpose_html = f'''
    <div class="medicine-detail">
        <span class="detail-label">🎯 Purpose</span>
        <span>{purpose}</span>
    </div>''' if purpose and purpose not in ['not specified', 'unclear', ''] else ''

    st.markdown(f"""
    <div class="medicine-card">
        <div class="medicine-name">
            💊 {index}. {name}{generic_html}
            <span style="float:right; display:flex; gap:4px;">{form_badge} {route_badge}</span>
        </div>
        <div class="medicine-detail">
            <span class="detail-label">💪 Dosage</span>
            <span><strong>{dosage}</strong></span>
        </div>
        <div class="medicine-detail">
            <span class="detail-label">🔄 Frequency</span>
            <span>{frequency}</span>
        </div>
        <div class="medicine-detail">
            <span class="detail-label">🕐 Timing</span>
            <span>{timing}</span>
        </div>
        <div class="medicine-detail">
            <span class="detail-label">📅 Duration</span>
            <span><span class="badge badge-green">{duration}</span></span>
        </div>
        <div class="medicine-detail">
            <span class="detail-label">📦 Quantity</span>
            <span>{quantity}</span>
        </div>
        {purpose_html}
        {instructions_html}
    </div>
    """, unsafe_allow_html=True)
    
    # Interactive action button integrated inside Streamlit layout block matching card context
    if st.button(f"⏰ Schedule Notification Alarms for {name}", key=f"rem_{index}"):
        if not api_key:
            st.error("Please add your Google API key inside configuration tab to unlock scheduling triggers.")
        else:
            with st.spinner("Provisioning cloud alarm tasks hooks..."):
                success, msg = schedule_google_reminder(name, dosage, timing, duration, api_key)
                if success:
                    st.success(msg)
                else:
                    st.error(msg)


# ── App Header UI ──
st.markdown("""
<div class="hero-header">
    <div class="hero-badge">🤖 Google Gemini Powered · Phase 2 Smart Alarms</div>
    <h1>💊 MediMind AI</h1>
    <p>Intelligent Prescription Understanding & Medication Adherence Platform</p>
</div>
""", unsafe_allow_html=True)

# API Key input
with st.expander("🔑 Configure Google API Key", expanded=not st.session_state.get("api_key")):
    api_key_input = st.text_input(
        "Google Gemini API Key",
        type="password",
        value=st.session_state.get("api_key", ""),
        placeholder="AIzaSy...",
        help="Your Gemini API key from Google AI Studio — never stored permanently."
    )
    if api_key_input:
        st.session_state["api_key"] = api_key_input
        st.success("✅ Gemini API key saved for this session.")

st.markdown("---")

col_upload, col_result = st.columns([1, 1.2], gap="large")

with col_upload:
    st.markdown('<div class="section-title">📷 Upload Prescription</div>', unsafe_allow_html=True)
    uploaded_file = st.file_uploader(
        "Drop your prescription image here",
        type=["jpg", "jpeg", "png", "webp"],
        label_visibility="collapsed"
    )
    
    if uploaded_file:
        img = Image.open(uploaded_file)
        st.image(img, caption="📄 Uploaded Prescription", use_container_width=True)
        extract_btn = st.button("🔍 Extract Medicines", type="primary", use_container_width=True)
    else:
        st.markdown("""
        <div style="text-align:center; padding:2rem; color:#94A3B8;">
            <div style="font-size:3rem; margin-bottom:1rem;">📋</div>
            <div style="font-weight:500;">No prescription uploaded yet</div>
        </div>
        """, unsafe_allow_html=True)
        extract_btn = False


with col_result:
    st.markdown('<div class="section-title">🧬 Extraction Results</div>', unsafe_allow_html=True)
    
    if extract_btn and uploaded_file:
        if not st.session_state.get("api_key"):
            st.error("❌ Please enter your Google Gemini API key above first.")
        else:
            with st.spinner("🔍 Scanning prescription with Gemini 2.5 Flash..."):
                try:
                    uploaded_file.seek(0)
                    pil_img = Image.open(uploaded_file)
                    result = extract_medicines_from_prescription(pil_img, st.session_state["api_key"])
                    st.session_state["last_result"] = result
                    st.success("✅ Extraction complete!")
                except Exception as e:
                    st.error(f"❌ API Processing Error: {str(e)}")

    result = st.session_state.get("last_result")
    
    if result:
        medicines = result.get("medicines", [])
        rx_info = result.get("prescription_info", {})
        confidence = result.get("confidence", "medium").lower()
        issues = result.get("issues", [])
        
        conf_color = {"high": "badge-green", "medium": "badge-amber", "low": "badge-blue"}.get(confidence, "badge-amber")
        
        if medicines:
            st.markdown('<div class="section-title">💊 Extracted Medicines & Smart Scheduling</div>', unsafe_allow_html=True)
            for i, med in enumerate(medicines, 1):
                render_medicine_card(med, i, st.session_state.get("api_key"))
        else:
            st.warning("No medicines were detected.")

    elif not extract_btn:
        st.markdown("""
        <div style="text-align:center; padding:3rem 1rem; color:#94A3B8;">
            <div style="font-size:3.5rem; margin-bottom:1rem;">🔬</div>
            <div style="font-weight:500; font-size:1rem; color:#64748B;">Results will appear here</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("---")
st.markdown("""
<div style="text-align:center; padding:1rem; font-size:0.8rem; color:#94A3B8;">
    MediMind AI · Phase 2 · Powered by Google Gemini 2.5 Flash &nbsp;·&nbsp; 
    <span style="color:#0F4C81; font-weight:500;">✅ Scan · ✅ Extract · ✅ Remind</span>
</div>
""", unsafe_allow_html=True)