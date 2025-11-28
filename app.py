import streamlit as st
import os
import google.generativeai as genai
from PyPDF2 import PdfReader
from dotenv import load_dotenv
from gtts import gTTS
import tempfile
import time

# 1. Load Keys
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
if not api_key:
    st.error("❌ API Key missing. Please check your .env file.")
    st.stop()
genai.configure(api_key=api_key)

# 2. Page Config & CSS
st.set_page_config(page_title="InterVue AI Pro", page_icon="🕵️", layout="wide")

st.markdown("""
    <style>
    .stChatMessage {border-radius: 10px; padding: 10px; border: 1px solid #333;}
    .report-card {background-color: #262730; padding: 20px; border-radius: 10px; border-left: 5px solid #ff4b4b;}
    </style>
    """, unsafe_allow_html=True)

# 3. Helper Functions
def get_working_model():
    try:
        # Prefer 'flash' models for speed, fallback to 'pro'
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                if 'flash' in m.name: return m.name
        for m in genai.list_models():
             if 'generateContent' in m.supported_generation_methods: return m.name
    except: return None

def text_to_speech(text):
    """Converts AI text to audio"""
    try:
        tts = gTTS(text=text, lang='en')
        with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
            tts.save(fp.name)
            return fp.name
    except: return None

def get_pdf_text(pdf):
    text = ""
    reader = PdfReader(pdf)
    for page in reader.pages:
        text += page.extract_text()
    return text

# 4. Session State Management
if "messages" not in st.session_state: st.session_state.messages = []
if "interview_active" not in st.session_state: st.session_state.interview_active = False
if "suspicious_count" not in st.session_state: st.session_state.suspicious_count = 0
if "last_question_time" not in st.session_state: st.session_state.last_question_time = 0

# 5. SIDEBAR: Controls
with st.sidebar:
    st.title("🕵️ Control Center")
    job_role = st.text_input("Target Role", "Software Engineer")
    uploaded_file = st.file_uploader("Candidate Resume", type="pdf")
    
    st.divider()
    
    # Feature 1: Voice Mode Toggle
    enable_voice = st.toggle("🗣️ Enable Voice Mode", value=True)
    
    # Feature 2: Camera Proctoring
    st.caption("📸 Identity Verification")
    camera_image = st.camera_input("Take photo to start")
    
    if uploaded_file and job_role and camera_image:
        if st.button("✅ Verify & Start Interview", type="primary"):
            st.session_state.interview_active = True
            st.session_state.messages = []
            st.session_state.suspicious_count = 0
            st.rerun()
            
    if st.session_state.interview_active:
        if st.button("🛑 End Interview"):
            st.session_state.interview_active = False
            st.session_state.generate_report = True
            st.rerun()

# 6. MAIN APP
st.title("🤖 InterVue AI: Professional Edition")

# A. Interview Logic
if st.session_state.interview_active:
    resume_text = get_pdf_text(uploaded_file)
    model_name = get_working_model()
    
    # FIRST TURN: System Start
    if len(st.session_state.messages) == 0:
        system_prompt = f"""
        You are a professional technical interviewer for {job_role}.
        Resume: {resume_text[:2000]}
        
        GOAL: Ask hard technical questions.
        1. Ask ONE question at a time.
        2. Keep it professional and concise.
        """
        model = genai.GenerativeModel(model_name)
        chat = model.start_chat(history=[])
        
        with st.spinner("Analyzing Resume..."):
            response = chat.send_message(system_prompt)
        
        st.session_state.chat_session = chat
        st.session_state.messages.append({"role": "assistant", "content": response.text})
        st.session_state.last_question_time = time.time() # Start timer
        st.rerun()

    # DISPLAY CHAT
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])
            # If it's the last AI message and Voice is ON, play audio
            if msg == st.session_state.messages[-1] and msg["role"] == "assistant" and enable_voice:
                audio_file = text_to_speech(msg["content"])
                if audio_file: st.audio(audio_file, format="audio/mp3")

    # USER INPUT
    if user_input := st.chat_input("Type your answer here..."):
        # Feature 3: Cheat Detection (Time Analysis)
        time_taken = time.time() - st.session_state.last_question_time
        word_count = len(user_input.split())
        
        # Rule: If answer is long (>30 words) but typed super fast (<4 seconds) -> SUSPICIOUS
        if word_count > 30 and time_taken < 4:
            st.toast("⚠️ Suspicious activity detected (Copy-Paste speed)", icon="🚫")
            st.session_state.suspicious_count += 1
            
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"): st.markdown(user_input)

        with st.chat_message("assistant"):
            with st.spinner("Interviewer is thinking..."):
                chat = st.session_state.chat_session
                response = chat.send_message(user_input)
                st.markdown(response.text)
                
                st.session_state.messages.append({"role": "assistant", "content": response.text})
                st.session_state.last_question_time = time.time() # Reset timer
                st.rerun()

# B. Report Generation
elif st.session_state.get("generate_report", False):
    st.header("📊 Final Candidate Report")
    
    # Show Proctoring Photo
    if camera_image:
        st.image(camera_image, caption="Verified Candidate ID", width=200)
    
    # Show Suspicious Flags
    if st.session_state.suspicious_count > 0:
        st.error(f"🚩 FLAG: {st.session_state.suspicious_count} suspicious copy-paste actions detected.")
    else:
        st.success("✅ No suspicious behavior detected.")

    with st.spinner("Generating detailed evaluation..."):
        history_text = "\n".join([f"{m['role']}: {m['content']}" for m in st.session_state.messages])
        
        eval_prompt = f"""
        Generate a hiring report based on this transcript.
        Transcript: {history_text}
        
        Format:
        1. Score (0-100)
        2. Technical Strengths
        3. Weaknesses
        4. Hire/No Hire Decision
        """
        
        model = genai.GenerativeModel(get_working_model())
        report = model.generate_content(eval_prompt).text
        
        st.markdown(f"<div class='report-card'>{report}</div>", unsafe_allow_html=True)
        
    if st.button("Start New"):
        st.session_state.generate_report = False
        st.rerun()

else:
    st.info("👈 Please fill in the details and take a photo to verify identity.")