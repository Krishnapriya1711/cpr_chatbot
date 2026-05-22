import streamlit as st
from gtts import gTTS
import tempfile
import os
import base64 # For embedding audio directly

# --- Configuration for Streamlit Page ---
st.set_page_config(page_title="CPR Pro Edition", layout="centered")
st.title("CPR – Voice Assistant")
st.markdown("### Multimode AI CPR Trainer for Medical Learners")

# --- Step Lists ---
step_modes = {
    "Adult": [
        {"title": "Step 1: Check Responsiveness", "description": "Gently shake the person and shout loudly. See if there's any response.", "image": "assets/step1.png"},
        {"title": "Step 2: Call Emergency Services", "description": "Immediately call emergency services 102/108 or ask someone nearby to call.", "image": "assets/step2.png", "call_ambulance": True},
        {"title": "Step 3: Check Breathing", "description": "Look, listen, and feel for breathing for no more than 10 seconds. If not breathing, call emergency services immediately!", "image": "assets/step3.png"},
        {"title": "Step 4: Open Airway", "description": "Put your palm on the person's forehead. Gently tilt the head back. With the other hand, gently lift the chin forward to open the airway.", "image": "assets/step4.jpg"},
        {"title": "Step 5: Check for Pulse", "description": "Feel the carotid artery (neck) and the radial artery (wrist) for pulse. Use two fingers gently.", "image": "assets/step5.jpg"},
        {"title": "Step 6: Hand Positioning", "description": "Place the heel of one hand on the center of the chest, then place the other hand on top and interlock the fingers.", "image": "assets/step6.jpg"},
        {"title": "Step 7: Compression Depth & Rate", "description": "Compress the chest at least 2 inches (5 cm) deep at a rate of 100–120 compressions per minute.", "image": "assets/step7.jpg"},
        {"title": "Step 8: Recoil and Rhythm", "description": "Allow full chest recoil between compressions. Keep a consistent rhythm.", "image": "assets/step8.jpg"},
        {"title": "Step 9: Give Rescue Breaths", "description": "Give 2 breaths after every 30 compressions. Ensure chest rises.", "image": "assets/step9.jpg"},
        {"title": "Step 10: Continue Until Help Arrives", "description": "Repeat 30:2 compressions to breaths until medical help arrives or person recovers.", "image": "assets/step9.jpg"}
],
    "Child": [
        {"title": "Step 1: Check Responsiveness", "description": "Tap and shout to check if the child responds.", "image": "assets/child_step1.png"},
        {"title": "Step 2: Call Emergency Services", "description": "Call 102/108 or assign someone else to do so.", "image": "assets/step2.png", "call_ambulance": True},
        {"title": "Step 3: Check Breathing", "description": "Look, listen, and feel for breathing.", "image": "assets/step3.png"},
        {"title": "Step 4: Chest Compressions", "description": "Use one hand; press 2 inches deep, 30 times.", "image": "assets/child_step4.png"},
        {"title": "Step 5: Rescue Breaths", "description": "Give 2 gentle breaths with visible chest rise.", "image": "assets/child_step5.png"},
        {"title": "Step 6: Repeat Cycle", "description": "Repeat 30 compressions and 2 breaths.", "image": "assets/child_step6.png"}
    ],

    "Infant": [
        {"title": "Step 1: Check Responsiveness", "description": "Tap foot and shout to check for response.", "image": "assets/infant_step1.png"},
        {"title": "Step 2: Call Emergency Services", "description": "Call emergency help immediately.", "image": "assets/step2.png", "call_ambulance": True},
        {"title": "Step 3: Breathing Check", "description": "Look at chest movement; listen for sounds.", "image": "assets/infant_step3.png"},
        {"title": "Step 4: Chest Compressions", "description": "Use two fingers at 1.5 inch depth, 30 times.", "image": "assets/infant_step4.jpg"},
        {"title": "Step 5: Rescue Breaths", "description": "Cover nose and mouth; give 2 puffs.", "image": "assets/infant_step5.png"},
        {"title": "Step 6: Continue CPR", "description": "Repeat compressions and breaths.", "image": "assets/step9.jpg"}
    ]
}

# --- Quiz Questions (Now separated by mode) ---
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

# --- Audio Functions ---
@st.cache_data
def generate_audio_bytes(text):
    """Generates audio from text and returns it as bytes."""
    tts = gTTS(text=text, lang='en')
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
        tts.save(fp.name)
        audio_path = fp.name
    
    with open(audio_path, "rb") as f:
        audio_bytes = f.read()
    
    os.unlink(audio_path) # Clean up the temporary file
    return audio_bytes

def play_audio_stream(audio_bytes):
    """Plays audio using st.audio."""
    st.audio(audio_bytes, format='audio/mp3', autoplay=True, loop=False) # loop=False to prevent continuous play


# --- Streamlit Session State Initialization ---
if "app_mode" not in st.session_state:
    st.session_state.app_mode = None # Can be 'Training' or 'Quiz'
if "cpr_mode" not in st.session_state:
    st.session_state.cpr_mode = None # Can be 'Adult', 'Child', 'Infant'
if "step" not in st.session_state:
    st.session_state.step = 0
if "quiz_score" not in st.session_state:
    st.session_state.quiz_score = 0
if "quiz_index" not in st.session_state:
    st.session_state.quiz_index = 0

# --- Function to Reset Application ---
def reset_app():
    st.session_state.app_mode = None
    st.session_state.cpr_mode = None
    st.session_state.step = 0
    st.session_state.quiz_score = 0
    st.session_state.quiz_index = 0

# --- Main Application Logic ---

# Top-level mode selection (Training vs. Quiz)
if st.session_state.app_mode is None:
    st.subheader("Select Application Mode")
    col1, col2 = st.columns(2)
    if col1.button("📚 Training Mode"):
        st.session_state.app_mode = "Training"
        st.rerun()
    if col2.button("📝 Quiz Mode"):
        st.session_state.app_mode = "Quiz"
        st.rerun()
    st.info("Choose whether you want to learn CPR or test your knowledge.")
    st.stop() # Stop further rendering until a top-level mode is selected

# If in Training Mode, select CPR sub-mode
if st.session_state.app_mode == "Training":
    if st.session_state.cpr_mode is None:
        st.subheader("Select CPR Training Scenario")
        col1, col2, col3 = st.columns(3)
        if col1.button("🧍 Adult CPR"):
            st.session_state.cpr_mode = "Adult"
            st.session_state.step = 0 # Ensure step is reset for new training mode
            st.rerun()
        if col2.button("🧒 Child CPR"):
            st.session_state.cpr_mode = "Child"
            st.session_state.step = 0
            st.rerun()
        if col3.button("👶 Infant CPR"):
            st.session_state.cpr_mode = "Infant"
            st.session_state.step = 0
            st.rerun()
        st.info("Select the age group for CPR training.")
        if st.button("🏠 Back to Main Menu"):
            reset_app()
            st.rerun()
        st.stop() # Stop here if CPR mode not selected yet

    # --- CPR Training Steps (when cpr_mode is selected) ---
    steps = step_modes[st.session_state.cpr_mode]
    step = steps[st.session_state.step]

    st.subheader(f"Training Mode: {st.session_state.cpr_mode} CPR - {step['title']}")
    st.write(step["description"])

    try:
        st.image(step["image"], use_column_width=True, caption=step["title"])
    except Exception as e:
        st.warning(f"Could not load image for this step. Error: {e}")
        st.info("Using placeholder images for demonstration. Replace with actual image paths in 'assets/' if running locally.")

    # Play audio using st.audio
    audio_bytes = generate_audio_bytes(step["description"])
    play_audio_stream(audio_bytes)

    if step.get("call_ambulance"):
        st.warning("🚨 **Immediate Action Required:** Call emergency services now!")
        if st.button("📞 Simulate Emergency Call"):
            st.success("📟 Emergency services notified! Please stay on the line and follow their instructions.")

    st.markdown("---") # Separator for better UI

    # --- Training Navigation Buttons ---
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("⬅️ Back Step") and st.session_state.step > 0:
            st.session_state.step -= 1
            st.rerun()
    with col2:
        if st.button("🔁 Restart Current Training"):
            st.session_state.step = 0
            st.rerun()
        if st.button("🔄 Change CPR Type"):
            st.session_state.cpr_mode = None # Go back to CPR type selection
            st.session_state.step = 0 # Reset step when changing type
            st.rerun()
    with col3:
        if st.session_state.step < len(steps) - 1:
            if st.button("➡️ Next Step"):
                st.session_state.step += 1
                st.rerun()
        else:
            # Offer to go to quiz or main menu after training completion
            st.info(f"You've completed {st.session_state.cpr_mode} CPR Training!")
            if st.button("📝 Go to Quiz for this mode"):
                st.session_state.app_mode = "Quiz"
                # Reset quiz state for the new quiz
                st.session_state.quiz_index = 0
                st.session_state.quiz_score = 0
                st.rerun()
            if st.button("🏠 Back to Main Menu", key="train_to_main_menu"):
                reset_app()
                st.rerun()

# If in Quiz Mode
elif st.session_state.app_mode == "Quiz":
    # If no CPR mode was selected previously for training, prompt for it for the quiz
    if st.session_state.cpr_mode is None:
        st.subheader("Select CPR Type for Quiz")
        col1, col2, col3 = st.columns(3)
        if col1.button("🧍 Adult Quiz"):
            st.session_state.cpr_mode = "Adult"
            st.session_state.quiz_index = 0 # Reset for new quiz
            st.session_state.quiz_score = 0
            st.rerun()
        if col2.button("🧒 Child Quiz"):
            st.session_state.cpr_mode = "Child"
            st.session_state.quiz_index = 0
            st.session_state.quiz_score = 0
            st.rerun()
        if col3.button("👶 Infant Quiz"):
            st.session_state.cpr_mode = "Infant"
            st.session_state.quiz_index = 0
            st.session_state.quiz_score = 0
            st.rerun()
        st.info("Choose the age group for your CPR quiz.")
        if st.button("🏠 Back to Main Menu", key="quiz_to_main_menu"):
            reset_app()
            st.rerun()
        st.stop() # Stop here if CPR mode not selected yet for quiz

    # Proceed with the quiz for the selected CPR mode
    current_quiz_questions = quiz_questions_by_mode.get(st.session_state.cpr_mode, [])
    
    if not current_quiz_questions: # Handle case where no questions are defined for a mode
        st.warning(f"No quiz questions available for {st.session_state.cpr_mode} CPR. Please choose another mode or add questions.")
        if st.button("🔄 Choose another CPR Type for Quiz"):
            st.session_state.cpr_mode = None # Go back to CPR type selection for quiz
            st.rerun()
        if st.button("🏠 Back to Main Menu", key="quiz_no_q_main_menu"):
            reset_app()
            st.rerun()
        st.stop()

    if st.session_state.quiz_index >= len(current_quiz_questions):
        st.success(f"🎓 **CPR Certification Quiz Complete for {st.session_state.cpr_mode}!** Your score: **{st.session_state.quiz_score} / {len(current_quiz_questions)}**")
        if st.button("🔁 Retake Quiz for this mode"):
            st.session_state.quiz_index = 0
            st.session_state.quiz_score = 0
            st.rerun()
        if st.button("🔄 Choose another CPR Type for Quiz", key="after_quiz_change_cpr"):
            st.session_state.cpr_mode = None # Go back to CPR type selection for quiz
            st.rerun()
        if st.button("🏠 Back to Main Menu", key="quiz_complete_main_menu"):
            reset_app()
            st.rerun()
    else:
        q = current_quiz_questions[st.session_state.quiz_index]
        st.subheader(f"🧠 Quiz {st.session_state.quiz_index + 1} ({st.session_state.cpr_mode} CPR): {q['question']}")
        
        user_answer = st.radio("Select your answer:", q["options"], key=f"quiz_option_{st.session_state.cpr_mode}_{st.session_state.quiz_index}")
        
        if st.button("Submit Answer", key=f"submit_quiz_{st.session_state.cpr_mode}_{st.session_state.quiz_index}"):
            if user_answer == q["answer"]:
                st.success("✅ Correct!")
                st.session_state.quiz_score += 1
            else:
                st.error(f"❌ Incorrect. The correct answer was: **{q['answer']}**")
            st.session_state.quiz_index += 1
            st.rerun()

    if st.button("🏠 Back to Main Menu", key="quiz_in_progress_main_menu"):
        reset_app()
        st.rerun()