import streamlit as st
from gtts import gTTS
import tempfile
import os
import time
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
import base64 # For audio embedding

# --- PAGE CONFIG ---
st.set_page_config(page_title="CPR Pro Incubate 2025", layout="wide")
st.title("CPR Pro - Multimode AI CPR Trainer")


# --- SESSION STATE ---
if "current_page" not in st.session_state:
    st.session_state.current_page = "Training"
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
# New session state variables for the timer
if "timer_running" not in st.session_state:
    st.session_state.timer_running = False
if "timer_start_time" not in st.session_state:
    st.session_state.timer_start_time = None
if "final_elapsed_time" not in st.session_state:
    st.session_state.final_elapsed_time = 0.0

# --- CPR TRAINING DATA ---
step_modes = {
    "Adult": [
        {"title": "Step 1: Check Responsiveness", "description": "Gently shake the person and shout loudly. See if there's any response.", "image": "assets/step1.jpg"},
        {"title": "Step 2: Call Emergency Services", "description": "Immediately call emergency services 102/108 or ask someone nearby to call.", "image": "assets/step2.png"},
        {"title": "Step 3: Check Breathing", "description": "Look, listen, and feel for breathing for no more than 10 seconds. If not breathing, call emergency services immediately!", "image": "assets/step3.jpg"},
        {"title": "Step 4: Open Airway", "description": "Put your palm on the person's forehead. Gently tilt the head back. With the other hand, gently lift the chin forward to open the airway.", "image": "assets/step4.jpg"},
        {"title": "Step 5: Check for Pulse", "description": "Feel the carotid artery (neck) and the radial artery (wrist) for pulse. Use two fingers gently.", "image": "assets/step5.jpg"},
        {"title": "Step 6: Hand Positioning", "description": "Place the heel of one hand on the center of the chest in line with the nipples, then place the heel of the other hand on top and interlock the fingers.", "image": "assets/step6.png"},
        {"title": "Step 7: Compression Depth & Rate", "description": "Compress the chest at least 2 inches (5 cm) deep at a rate of 100–120 compressions per minute.", "image": "assets/step7.png"},
        {"title": "Step 8: Recoil and Rhythm", "description": "Allow full chest recoil between compressions. Keep a consistent rhythm.", "image": "assets/step7.jpg"},
        {"title": "Step 9: Give Rescue Breaths", "description": "Give 2 breaths after every 30 compressions. Ensure chest rises.", "image": "assets/step9.png"},
        {"title": "Step 10: Continue Until Help Arrives", "description": "Repeat 30:2 compressions to breaths until medical help arrives or person recovers.", "image": "assets/step10.jpg"}
    ],
    "Child": [
        {"title": "Step 1: Check Responsiveness", "description": "Tap and shout to check if the child responds.", "image": "assets/child_step1.png"},
        {"title": "Step 2: Call Emergency Services", "description": "Call 102/108 or assign someone else to do so.", "image": "assets/step2.png"},
        {"title": "Step 3: Check Breathing", "description": "Look, listen, and feel for breathing.", "image": "assets/child_step3.png"},
        {"title": "Step 4: Chest Compressions", "description": "Use one hand and place the other hand on top for support, keep elbows locked; press 2 inches deep, 30 times.", "image": "assets/child_step4.png"},
        {"title": "Step 5: Rescue Breaths", "description": "Gently tilt the head back, pinch the nose and give 2 gentle breaths with visible chest rise.", "image": "assets/child_step5.png"},
        {"title": "Step 6: Repeat Cycle", "description": "Repeat 30 compressions and 2 breaths.", "image": "assets/child_step6.png"}
    ],
    "Infant": [
        {"title": "Step 1: Check Responsiveness", "description": "Tap foot and shout to check for response.", "image": "assets/infant_step1.png"},
        {"title": "Step 2: Call Emergency Services", "description": "Call emergency help immediately.", "image": "assets/step2.png"},
        {"title": "Step 3: Breathing Check", "description": "Look at chest movement; listen for sounds.", "image": "assets/infant_step3.png"},
        {"title": "Step 4: Chest Compressions", "description": "Use two fingers at 1.5 inch depth, 30 times.", "image": "assets/infant_step4.png"},
        {"title": "Step 5: Rescue Breaths", "description": "Cover nose and mouth; give 2 puffs.", "image": "assets/infant_step5.png"},
        {"title": "Step 6: Continue CPR", "description": "Repeat compressions and breaths.", "image": "assets/child_step9.jpg"}
    ]
}

quiz_questions_by_mode = {
    "Adult": [
        {"question": "What is the recommended chest compression rate for adults?", "options": ["60–80/min", "80–100/min", "100–120/min", "140–160/min"], "answer": "100–120/min"},
        {"question": "What is the correct depth for adult chest compressions?", "options": ["1 inch", "1.5 inches", "2 inches", "3 inches"], "answer": "2 inches"},
        {"question": "How many rescue breaths should follow 30 compressions in adult CPR?", "options": ["1", "2", "5", "10"], "answer": "2"},
        {"question": "What is the first step in adult CPR?", "options": ["Start compressions", "Call ambulance", "Check responsiveness", "Check pulse"], "answer": "Check responsiveness"},
        {"question": "Which part of hand is used for adult chest compressions?", "options": ["Fingertips", "Heel of one hand", "Two fingers", "Palm only"], "answer": "Heel of one hand"}
    ],
    "Child": [
        {"question": "What is the recommended chest compression rate for children?", "options": ["60–80/min", "80–100/min", "100–120/min", "140–160/min"], "answer": "100–120/min"},
        {"question": "What is the correct depth for child chest compressions?", "options": ["1 inch", "1.5 inches", "2 inches", "2.5 inches"], "answer": "2 inches"},
        {"question": "How many hands should typically be used for child chest compressions?", "options": ["Both hands", "One hand", "Two fingers", "Heel of one hand and tips of other"], "answer": "One hand"},
        {"question": "What is the compression to breath ratio for single rescuer child CPR?", "options": ["15:2", "30:2", "5:1", "5:2"], "answer": "30:2"},
        {"question": "When checking for breathing in a child, for how long should you look, listen, and feel?", "options": ["No more than 5 seconds", "No more than 10 seconds", "15 seconds", "30 seconds"], "answer": "No more than 10 seconds"}
    ],
    "Infant": [
        {"question": "What is the recommended chest compression rate for infants?", "options": ["60–80/min", "80–100/min", "100–120/min", "140–160/min"], "answer": "100–120/min"},
        {"question": "What is the correct depth for infant chest compressions?", "options": ["0.5 inch", "1 inch", "1.5 inches", "2 inches"], "answer": "1.5 inches"},
        {"question": "Which fingers are typically used for infant chest compressions?", "options": ["Index and middle fingers", "Thumb and index finger", "Two fingers", "Heel of one hand"], "answer": "Two fingers"},
        {"question": "When giving rescue breaths to an infant, what should you cover with your mouth?", "options": ["Only the mouth", "Only the nose", "Nose and mouth", "Cheeks"], "answer": "Nose and mouth"},
        {"question": "What is the primary way to check responsiveness in an infant?", "options": ["Shaking vigorously", "Calling their name loudly", "Tapping the foot", "Checking for pulse immediately"], "answer": "Tapping the foot"}
    ]
}

# --- AUDIO FUNCTIONS ---
@st.cache_data
def generate_audio_bytes(text):
    """Generates audio from text and returns it as bytes."""
    tts = gTTS(text=text, lang='en')
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
        tts.save(fp.name)
        audio_path = fp.name
    
    with open(audio_path, "rb") as f:
        audio_bytes = f.read()
    
    os.unlink(audio_path)
    return audio_bytes

def play_audio_stream(audio_bytes):
    """Plays audio using st.audio."""
    st.audio(audio_bytes, format='audio/mp3', autoplay=True, loop=False)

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
    
    # Reset compressions if mode changes
    if 'last_sim_mode' not in st.session_state or st.session_state.last_sim_mode != mode:
        st.session_state.compressions = []
        st.session_state.last_sim_mode = mode
    
    col_timer, col_rate = st.columns(2)

    if st.session_state.timer_running:
        elapsed_time = time.time() - st.session_state.timer_start_time
        minutes, seconds = divmod(elapsed_time, 60)
        col_timer.metric("Elapsed Time", f"{int(minutes):02d}:{int(seconds):02d}")
        
        if st.button("Stop Simulation"):
            st.session_state.timer_running = False
            st.session_state.final_elapsed_time = elapsed_time
            st.rerun()

        if st.button("⬇ Compression"):
            st.session_state.compressions.append(time.time())
            st.rerun() 
            
        if len(st.session_state.compressions) > 1:
            intervals = [st.session_state.compressions[i] - st.session_state.compressions[i-1] for i in range(1, len(st.session_state.compressions))]
            if intervals:
                avg_interval = sum(intervals) / len(intervals)
                rate = 60 / avg_interval
                col_rate.metric("Compressions Per Minute", f"{rate:.1f}")
                if rate < 100:
                    st.warning("Too Slow ⏳")
                elif rate > 120:
                    st.warning("Too Fast ⚡")
                else:
                    st.success("Perfect ✅")

    else:
        # Initial or stopped state
        if st.button("Start Simulation"):
            st.session_state.timer_running = True
            st.session_state.timer_start_time = time.time()
            st.session_state.compressions = []
            st.session_state.final_elapsed_time = 0.0
            st.rerun()

        if st.session_state.final_elapsed_time > 0 and len(st.session_state.compressions) > 1:
            st.success("Simulation Complete!")
            final_rate = (len(st.session_state.compressions) - 1) / (st.session_state.final_elapsed_time - (st.session_state.compressions[0] - st.session_state.timer_start_time)) * 60
            col_timer.metric("Final Time", f"{int(st.session_state.final_elapsed_time // 60):02d}:{int(st.session_state.final_elapsed_time % 60):02d}")
            col_rate.metric("Final Average Rate", f"{final_rate:.1f}")
            st.info(f"You performed {len(st.session_state.compressions)} compressions in total.")


# --- AED & FIRST AID ---
def aed_first_aid():
    st.subheader("AED & First Aid Guide")
    st.image("assets/aed.png", caption="AED Pad Placement")
    st.markdown("""
    1. Turn on AED and follow voice prompts.
    2. Attach pads as shown.
    3. Stand clear during analysis & shock.
    """)
    st.image("assets/choking.png", caption="Choking First Aid")
    st.markdown("""
    1. Ask the person if they are choking and can speak.
    2. Stand behind and give 5 back blows between the shoulder blades.
    3. If the object is still stuck, perform 5 abdominal thrusts (Heimlich maneuver).
    4. Repeat until the object is expelled or the person becomes unresponsive.
    """)

    st.image("assets/recovery.png", caption="Recovery Position")
    st.markdown("""
    1. Kneel beside the person and make sure they are breathing.
    2. Place the arm nearest you at a right angle to their body.
    3. Pull the far knee up and roll the person onto their side.
    4. Tilt the head back slightly to keep the airway open.
    """)

    st.image("assets/bleeding.png", caption="Bleeding Control")
    st.markdown("""
    1. Put on gloves if available.
    2. Apply firm, direct pressure on the wound using a clean cloth.
    3. Keep pressure until bleeding stops or help arrives.
    4. If bleeding continues, apply a bandage and keep the injured area elevated.
    5. If the bleeding is severe, apply a tourniquet above the wound if trained to do so.""")



# --- BUTTON NAVIGATION MENU ---
st.markdown("---")
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    if st.button("Training", use_container_width=True):
        st.session_state.current_page = "Training"
        st.rerun()
with col2:
    if st.button("Quiz", use_container_width=True):
        st.session_state.current_page = "Quiz"
        st.rerun()
with col3:
    if st.button("Simulator", use_container_width=True):
        st.session_state.current_page = "Simulator"
        st.rerun()
with col4:
    if st.button("AED & First Aid", use_container_width=True):
        st.session_state.current_page = "AED & First Aid"
        st.rerun()
with col5:
    if st.button("Certificate", use_container_width=True):
        st.session_state.current_page = "Certificate"
        st.rerun()
st.markdown("---")


# --- CONDITIONAL RENDERING OF CONTENT ---

if st.session_state.current_page == "Training":
    st.header("CPR Training")
    mode = st.selectbox("Select CPR Mode:", ["Adult", "Child", "Infant"], key="train_mode", on_change=lambda: st.session_state.update(step=0))
    steps = step_modes.get(mode, [])

    if not steps:
        st.warning(f"No training steps available for {mode} CPR.")
    else:
        step = steps[st.session_state.step]
        st.subheader(f"Training: {mode} CPR - {step['title']}")
        st.image(step["image"], caption=step["title"], use_column_width=True)
        st.write(step["description"])
        
        audio_bytes = generate_audio_bytes(step["description"])
        play_audio_stream(audio_bytes)
        
        st.progress((st.session_state.step + 1) / len(steps))
        
        col1, col2 = st.columns(2)
        with col1:
            if st.session_state.step > 0:
                if st.button("⬅ Previous"):
                    st.session_state.step -= 1
                    st.rerun()
        with col2:
            if st.session_state.step < len(steps) - 1:
                if st.button("➡ Next"):
                    st.session_state.step += 1
                    st.rerun()
            else:
                st.info("You've completed this training module. Ready for a quiz?")
                if st.button("Go to Quiz"):
                    st.session_state.current_page = "Quiz"
                    st.session_state.quiz_index = 0
                    st.session_state.quiz_score = 0
                    st.rerun()
    
    st.markdown("---")
    if st.button("Restart Training", key="restart_training"):
        st.session_state.step = 0
        st.rerun()

elif st.session_state.current_page == "Quiz":
    st.header("CPR Quiz")
    mode = st.selectbox("Select Quiz Mode:", ["Adult", "Child", "Infant"], key="quiz_mode", on_change=lambda: st.session_state.update(quiz_index=0, quiz_score=0))
    questions = quiz_questions_by_mode.get(mode, [])
    
    if not questions:
        st.warning(f"No quiz questions available for {mode} CPR. Please add questions to the data.")
    elif st.session_state.quiz_index < len(questions):
        q = questions[st.session_state.quiz_index]
        st.subheader(f"Quiz {st.session_state.quiz_index + 1}: {q['question']}")
        
        user_answer = st.radio("Choose one:", q["options"], key=f"q_{st.session_state.quiz_index}")
        
        if st.button("Submit Answer", key=f"submit_{st.session_state.quiz_index}"):
            if user_answer == q["answer"]:
                st.success("Correct ✅")
                st.session_state.quiz_score += 1
            else:
                st.error(f"Wrong ❌ (Correct: {q['answer']})")
            
            st.session_state.quiz_index += 1
            st.rerun()
    else:
        st.success(f"Quiz complete! Final score: {st.session_state.quiz_score}/{len(questions)}")
        
        if st.session_state.quiz_score >= len(questions) * 0.7:
            st.session_state.certificate_ready = True
            st.info("You passed the quiz! You can now generate your certificate from the 'Certificate' menu.")
        else:
            st.warning("You did not pass the quiz. Please review the training material and try again.")
        
        st.markdown("---")
        if st.button("Retake Quiz", key="retake_quiz"):
            st.session_state.quiz_index = 0
            st.session_state.quiz_score = 0
            st.session_state.certificate_ready = False
            st.rerun()

elif st.session_state.current_page == "Simulator":
    st.header("CPR Simulator")
    cpr_simulator()

elif st.session_state.current_page == "AED & First Aid":
    st.header(" AED & First Aid Guide")
    aed_first_aid()

elif st.session_state.current_page == "Certificate":
    st.header("Certificate")
    if st.session_state.certificate_ready:
        name = st.text_input("Enter your name:", key="cert_name")
        mode = st.selectbox("Select CPR Mode for Certificate:", ["Adult", "Child", "Infant"], key="cert_mode")
        
        if st.button("Generate PDF"):
            if not name:
                st.warning("Please enter your name to generate the certificate.")
            else:
                try:
                    total_questions = len(quiz_questions_by_mode.get(mode, []))
                    if total_questions == 0:
                        st.error("Cannot generate certificate: No quiz data for this mode.")
                    else:
                        pdf_path = generate_certificate(name, mode, st.session_state.quiz_score, total_questions)
                        with open(pdf_path, "rb") as f:
                            st.download_button(
                                "✅ Download Certificate",
                                f,
                                file_name=f"CPR_Certificate_{name}.pdf",
                                mime="application/pdf"
                            )
                        os.remove(pdf_path)
                except Exception as e:
                    st.error(f"An error occurred while generating the certificate: {e}")
    else:
        st.info("Complete a quiz with a passing score to unlock and generate a certificate.")