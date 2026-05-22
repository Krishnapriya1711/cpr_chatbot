import streamlit as st
from gtts import gTTS
import tempfile
import os
import time
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

# --- PAGE CONFIG ---
st.set_page_config(page_title="CPR Pro – Incubate 2025", layout="wide")
st.title("🚑 CPR Pro – Multimode AI CPR Trainer")

# --- SESSION STATE ---
if "cpr_mode" not in st.session_state:
    st.session_state.cpr_mode = "Adult"
if "step" not in st.session_state:
    st.session_state.step = 0
if "quiz_index" not in st.session_state:
    st.session_state.quiz_index = 0
if "quiz_score" not in st.session_state:
    st.session_state.quiz_score = 0
if "compressions" not in st.session_state:
    st.session_state.compressions = []
if "certificate_ready" not in st.session_state:
    st.session_state.certificate_ready = False

# --- CPR TRAINING DATA ---
step_modes = {
    "Adult": [
        {"title": "Step 1: Check Responsiveness", "description": "Gently shake the person and shout loudly. See if there's any response.", "image": "assets/step1.png"},
        {"title": "Step 2: Call Emergency Services", "description": "Immediately call emergency services 102/108 or ask someone nearby to call.", "image": "assets/step2.png"},
        {"title": "Step 3: Check Breathing", "description": "Look, listen, and feel for breathing for no more than 10 seconds. If not breathing, call emergency services immediately!", "image": "assets/step3.png"},
        {"title": "Step 4: Open Airway", "description": "Tilt the head back and lift the chin to open the airway.", "image": "assets/step4.jpg"},
        {"title": "Step 5: Check for Pulse", "description": "Feel the carotid artery (neck) for pulse.", "image": "assets/step5.jpg"},
        {"title": "Step 6: Hand Positioning", "description": "Place heel of one hand on the center of the chest, then place the other hand on top and interlock the fingers.", "image": "assets/step6.jpg"},
        {"title": "Step 7: Compression Depth & Rate", "description": "Compress the chest at least 2 inches deep at a rate of 100–120 compressions per minute.", "image": "assets/step7.jpg"},
        {"title": "Step 8: Recoil and Rhythm", "description": "Allow full chest recoil between compressions. Keep a consistent rhythm.", "image": "assets/step8.jpg"},
        {"title": "Step 9: Give Rescue Breaths", "description": "Give 2 breaths after every 30 compressions. Ensure chest rises.", "image": "assets/step9.jpg"},
        {"title": "Step 10: Continue Until Help Arrives", "description": "Repeat 30:2 compressions to breaths until medical help arrives or person recovers.", "image": "assets/step9.jpg"}
    ],
    "Child": [
        {"title": "Step 1: Check Responsiveness", "description": "Tap and shout to check if the child responds.", "image": "assets/child_step1.png"},
        {"title": "Step 2: Call Emergency Services", "description": "Call 102/108 or assign someone else to do so.", "image": "assets/step2.png"},
        {"title": "Step 3: Check Breathing", "description": "Look, listen, and feel for breathing.", "image": "assets/step3.png"},
        {"title": "Step 4: Chest Compressions", "description": "Use one hand; press 2 inches deep, 30 times.", "image": "assets/child_step4.png"},
        {"title": "Step 5: Rescue Breaths", "description": "Give 2 gentle breaths with visible chest rise.", "image": "assets/child_step5.png"},
        {"title": "Step 6: Repeat Cycle", "description": "Repeat 30 compressions and 2 breaths.", "image": "assets/child_step6.png"}
    ],
    "Infant": [
        {"title": "Step 1: Check Responsiveness", "description": "Tap foot and shout to check for response.", "image": "assets/infant_step1.png"},
        {"title": "Step 2: Call Emergency Services", "description": "Call emergency help immediately.", "image": "assets/step2.png"},
        {"title": "Step 3: Breathing Check", "description": "Look at chest movement; listen for sounds.", "image": "assets/infant_step3.png"},
        {"title": "Step 4: Chest Compressions", "description": "Use two fingers at 1.5 inch depth, 30 times.", "image": "assets/infant_step4.jpg"},
        {"title": "Step 5: Rescue Breaths", "description": "Cover nose and mouth; give 2 puffs.", "image": "assets/infant_step5.png"},
        {"title": "Step 6: Continue CPR", "description": "Repeat compressions and breaths.", "image": "assets/step9.jpg"}
    ]
}

quiz_questions_by_mode = {
    "Adult": [
        {"question": "What is the recommended chest compression rate for adults?", "options": ["60–80/min", "80–100/min", "100–120/min"], "answer": "100–120/min"},
        {"question": "What is the correct depth for adult chest compressions?", "options": ["1 inch", "2 inches", "3 inches"], "answer": "2 inches"},
        {"question": "How many rescue breaths should follow 30 compressions in adult CPR?", "options": ["1", "2"], "answer": "2"}
    ],
    "Child": [
        {"question": "Compression rate for children?", "options": ["60–80/min", "100–120/min"], "answer": "100–120/min"},
        {"question": "Depth for child chest compressions?", "options": ["1.5 inches", "2 inches"], "answer": "2 inches"},
        {"question": "Compression to breath ratio (single rescuer)?", "options": ["15:2", "30:2"], "answer": "30:2"}
    ],
    "Infant": [
        {"question": "Compression rate for infants?", "options": ["60–80/min", "100–120/min"], "answer": "100–120/min"},
        {"question": "Depth for infant compressions?", "options": ["1 inch", "1.5 inches"], "answer": "1.5 inches"},
        {"question": "Which fingers are used?", "options": ["Two fingers", "Heel of one hand"], "answer": "Two fingers"}
    ]
}

# --- AUDIO FUNCTION ---
def play_audio(text):
    tts = gTTS(text=text, lang="en")
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
        tts.save(fp.name)
        st.audio(fp.name, format="audio/mp3")
    os.unlink(fp.name)

# --- CERTIFICATE FUNCTION ---
def generate_certificate(name, mode, score, total):
    file_path = f"{name}_{mode}_CPR_Certificate.pdf"
    c = canvas.Canvas(file_path, pagesize=A4)
    c.setFont("Helvetica-Bold", 24)
    c.drawCentredString(300, 770, "Certificate of Completion")
    c.setFont("Helvetica", 16)
    c.drawCentredString(300, 720, f"This certifies that")
    c.setFont("Helvetica-Bold", 18)
    c.drawCentredString(300, 690, name)
    c.setFont("Helvetica", 16)
    c.drawCentredString(300, 660, f"has successfully completed the {mode} CPR Training Quiz")
    c.drawCentredString(300, 630, f"with a score of {score}/{total}")
    c.setFont("Helvetica", 12)
    c.drawString(50, 580, f"Date: {datetime.now().strftime('%d %B %Y')}")
    c.showPage()
    c.save()
    return file_path

# --- CPR SIMULATOR ---
def cpr_simulator():
    mode = st.selectbox("Select CPR Mode to Simulate:", ["Adult", "Child", "Infant"], key="sim_mode")
    st.write(f"Click the button below to simulate chest compressions for {mode}. Target rate: **100–120/min**.")
    if st.button("⬇ Compression"):
        st.session_state.compressions.append(time.time())
    if len(st.session_state.compressions) > 1:
        intervals = [st.session_state.compressions[i] - st.session_state.compressions[i-1] for i in range(1, len(st.session_state.compressions))]
        if intervals:
            avg_interval = sum(intervals) / len(intervals)
            rate = 60 / avg_interval
            st.metric("Compressions Per Minute", f"{rate:.1f}")
            if rate < 100:
                st.warning("Too Slow ⏳")
            elif rate > 120:
                st.warning("Too Fast ⚡")
            else:
                st.success("Perfect ✅")

# --- AED & FIRST AID ---
def aed_first_aid():
    st.subheader("⚡ AED & First Aid Guide")
    st.image("assets/aed.png", caption="AED Pad Placement")
    st.markdown("""
    1. Turn on AED and follow voice prompts.  
    2. Attach pads as shown.  
    3. Stand clear during analysis & shock.  
    """)
    st.image("assets/choking.png", caption="Choking First Aid")
    st.image("assets/recovery.png", caption="Recovery Position")
    st.image("assets/bleeding.png", caption="Bleeding Control")

# --- MAIN TABS ---
tab1, tab2, tab3, tab4, tab5 = st.tabs(["📚 Training", "📝 Quiz", "🖱 Simulator", "⚡ AED & First Aid", "📜 Certificate"])

# --- TRAINING TAB ---
with tab1:
    mode = st.selectbox("Select CPR Mode:", ["Adult", "Child", "Infant"], key="train_mode")
    steps = step_modes[mode]
    step = steps[st.session_state.step]
    st.image(step["image"], caption=step["title"], use_column_width=True)
    st.write(step["description"])
    play_audio(step["description"])
    st.progress((st.session_state.step + 1) / len(steps))
    col1, col2 = st.columns(2)
    if col1.button("⬅ Previous") and st.session_state.step > 0:
        st.session_state.step -= 1
        st.rerun()
    if col2.button("➡ Next"):
        if st.session_state.step < len(steps) - 1:
            st.session_state.step += 1
            st.rerun()

# --- QUIZ TAB ---
with tab2:
    mode = st.selectbox("Select Quiz Mode:", ["Adult", "Child", "Infant"], key="quiz_mode")
    questions = quiz_questions_by_mode[mode]
    if st.session_state.quiz_index < len(questions):
        q = questions[st.session_state.quiz_index]
        st.write(q["question"])
        ans = st.radio("Choose one:", q["options"], key=f"q_{st.session_state.quiz_index}")
        if st.button("Submit Answer"):
            if ans == q["answer"]:
                st.success("Correct ✅")
                st.session_state.quiz_score += 1
            else:
                st.error(f"Wrong ❌ (Correct: {q['answer']})")
            st.session_state.quiz_index += 1
            st.rerun()
    else:
        st.success(f"Quiz complete! Score: {st.session_state.quiz_score}/{len(questions)}")
        st.session_state.certificate_ready = True

# --- SIMULATOR TAB ---
with tab3:
    cpr_simulator()

# --- AED TAB ---
with tab4:
    aed_first_aid()

# --- CERTIFICATE TAB ---
with tab5:
    if st.session_state.certificate_ready:
        name = st.text_input("Enter your name:")
        mode = st.selectbox("Select Mode for Certificate:", ["Adult", "Child", "Infant"], key="cert_mode")
        if st.button("Generate PDF"):
            pdf_path = generate_certificate(name, mode, st.session_state.quiz_score, len(quiz_questions_by_mode[mode]))
            with open(pdf_path, "rb") as f:
                st.download_button("Download Certificate", f, file_name=pdf_path)
            os.remove(pdf_path)
    else:
        st.info("Complete the quiz to unlock certificate.")
