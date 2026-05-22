import streamlit as st
from gtts import gTTS
import tempfile
import streamlit.components.v1 as components

# -------------------- Step Definitions --------------------
step_modes = {
    "Adult": [
        {"title": "Step 1: Check Responsiveness", "description": "Gently shake the person and shout loudly. See if there's any response.", "image": "assets/step1.png"},
        {"title": "Step 2: Call Emergency Services", "description": "Immediately call emergency services 102/108 or ask someone nearby to call.", "image": "assets/step2.png", "call_ambulance": True},
        {"title": "Step 3: Check Breathing", "description": "Look, listen, and feel for breathing for no more than 10 seconds.", "image": "assets/step3.png"},
        {"title": "Step 4: Open Airway", "description": "Tilt the head back and lift the chin to open airway.", "image": "assets/step4.jpg"},
        {"title": "Step 5: Check for Pulse", "description": "Feel the carotid pulse with two fingers.", "image": "assets/step5.jpg"},
        {"title": "Step 6: Start Compressions", "description": "Place hands and begin compressions 100–120/min.", "image": "assets/step6.jpg"},
        {"title": "Step 7: Rescue Breaths", "description": "Give 2 breaths after 30 compressions.", "image": "assets/step9.jpg"},
        {"title": "Step 8: Continue Until Help Arrives", "description": "Repeat 30:2 cycle until professional help arrives.", "image": "assets/step9.jpg"}
    ]
}

quiz_questions = [
    {"question": "What is the recommended chest compression rate for adults?", "options": ["60–80/min", "80–100/min", "100–120/min", "140–160/min"], "answer": "100–120/min"},
    {"question": "What is the correct depth for adult chest compressions?", "options": ["1 inch", "1.5 inches", "2 inches", "3 inches"], "answer": "2 inches"},
    {"question": "What is the first step in CPR?", "options": ["Start compressions", "Call ambulance", "Check responsiveness", "Check pulse"], "answer": "Check responsiveness"},
]

# -------------------- Audio Playback --------------------
def generate_audio(text):
    tts = gTTS(text=text, lang='en')
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp3") as fp:
        tts.save(fp.name)
        return fp.name

def play_audio(audio_path):
    components.html(f'''
    <audio autoplay>
        <source src="file://{audio_path}" type="audio/mp3">
    </audio>
    ''', height=0)

# -------------------- App Config & State --------------------
st.set_page_config("CPR Voice Trainer", layout="centered")
st.title("🚨 CPR Voice-Assisted Trainer")

# Initialize state
if "mode" not in st.session_state: st.session_state.mode = None
if "step" not in st.session_state: st.session_state.step = 0
if "quiz_mode" not in st.session_state: st.session_state.quiz_mode = False
if "quiz_index" not in st.session_state: st.session_state.quiz_index = 0
if "quiz_score" not in st.session_state: st.session_state.quiz_score = 0

# -------------------- Mode Selection --------------------
if st.session_state.mode not in step_modes:
    st.subheader("Select CPR Training Mode")
    col1, _, col2 = st.columns([1,0.1,1])
    if col1.button("🧍 Adult"):
        st.session_state.mode = "Adult"
        st.rerun()
    st.stop()

# -------------------- Step Content --------------------
steps = step_modes[st.session_state.mode]

# -------------------- Quiz Section --------------------
def show_quiz():
    q = quiz_questions[st.session_state.quiz_index]
    st.subheader(f"🧠 Quiz {st.session_state.quiz_index+1}: {q['question']}")
    for option in q["options"]:
        if st.button(option):
            correct = option == q["answer"]
            if correct:
                st.success("✅ Correct!")
                st.session_state.quiz_score += 1
            else:
                st.error(f"❌ Incorrect. Correct answer: {q['answer']}")
            st.session_state.quiz_index += 1
            st.rerun()

if st.session_state.quiz_mode:
    if st.session_state.quiz_index >= len(quiz_questions):
        st.success(f"🎓 Training complete! Final Score: {st.session_state.quiz_score}/{len(quiz_questions)}")
        if st.button("🔁 Restart"):
            for key in ["step", "mode", "quiz_mode", "quiz_index", "quiz_score"]:
                st.session_state[key] = 0 if key != "mode" else None
            st.rerun()
    else:
        show_quiz()
    st.stop()

# -------------------- Step View --------------------
if st.session_state.step >= len(steps):
    st.session_state.quiz_mode = True
    st.rerun()

step = steps[st.session_state.step]
st.subheader(step["title"])
st.write(step["description"])

try:
    st.image(step["image"], use_column_width=True)
except:
    st.warning("📸 Image not found!")

# 🎧 Play Audio
audio_path = generate_audio(step["description"])
play_audio(audio_path)

if step.get("call_ambulance"):
    st.warning("📞 Call emergency services!")
    if st.button("📟 Simulate Emergency Call"):
        st.success("🚑 Emergency services notified.")

# -------------------- Navigation --------------------
col1, col2, col3 = st.columns(3)
with col1:
    if st.button("⬅️ Back") and st.session_state.step > 0:
        st.session_state.step -= 1
        st.rerun()
with col2:
    if st.button("🔁 Restart"):
        for key in ["step", "mode", "quiz_mode", "quiz_score", "quiz_index"]:
            st.session_state[key] = 0 if key != "mode" else None
        st.rerun()
with col3:
    if st.button("➡️ Next"):
        st.session_state.step += 1
        st.rerun()

st.caption("🩺 CPR Pro Edition | Academic Use Only © 2025")
