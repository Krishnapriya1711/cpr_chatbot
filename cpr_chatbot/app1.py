import streamlit as st
from PIL import Image

st.set_page_config(page_title="CPR Training Chatbot", layout="centered")
st.title("CPR Training Chatbot")

if "step" not in st.session_state:
    st.session_state.step = 0
if "started" not in st.session_state:
    st.session_state.started = False

steps = [
    {
        "title": "Step 1: Check Responsiveness",
        "description": "Gently shake the person and shout loudly. See if there's any response.",
        "image": "assets/step1.png"
    },

    {
        "title": "Step 2: Call Emergency Services",
        "description": "Immediately call emergency services 102/108 or ask someone nearby to call.",
        "image": "assets/step2.png",
        "call_ambulance": True
    },

    {
        "title": "Step 3: Check Breathing",
        "description": "Look, listen, and feel for breathing for no more than 10 seconds. If not breathing, call emergency services immediately!",
        "image": "assets/step3.png"
    },
    {
        "title": "Step 4: Open Airway",
        "description": "Put your palm on the person's forehead. Gently tilt the head back. With the other hand, gently lift the chin forward to open the airway.",
        "image": "assets/step4.jpg"
    },
    {
        "title": "Step 5: Check for Pulse",
        "description": "Feel the carotid artery (neck) and the radial artery (wrist) for pulse. Use two fingers gently.",
        "image": "assets/step5.jpg"
    },
    {
        "title": "Step 6: Hand Positioning",
        "description": "Place the heel of one hand on the center of the chest, then place the other hand on top and interlock the fingers.",
        "image": "assets/step6.jpg"
    },
    {
        "title": "Step 7: Compression Depth & Rate",
        "description": "Compress the chest at least 2 inches (5 cm) deep at a rate of 100–120 compressions per minute.",
        "image": "assets/step7.jpg"
    },
    {
        "title": "Step 8: Recoil and Rhythm",
        "description": "Allow full chest recoil between compressions. Keep a consistent rhythm.",
        "image": "assets/step8.jpg"
    },
    {
        "title": "Step 9: Give Rescue Breaths",
        "description": "Give 2 breaths after every 30 compressions. Ensure chest rises.",
        "image": "assets/step9.jpg"
    },
    {
        "title": "Step 10: Continue Until Help Arrives",
        "description": "Repeat 30:2 compressions to breaths until medical help arrives or person recovers.",
        "image": "assets/step9.jpg"
    }
]

def show_step(step_data):
    st.subheader(step_data["title"])
    st.write(step_data["description"])
    try:
        st.image(step_data["image"], use_column_width=True)
    except:
        st.warning("Image not found. Please place it in the assets folder.")
    if step_data.get("call_ambulance"):
        st.warning("Call emergency services now 102/108!")
        if st.button("Simulate Call to Ambulance"):
            st.success("Emergency services have been notified!")

if not st.session_state.started:
    st.info("Welcome! This chatbot will guide you step-by-step through CPR. Click below to begin.")
    if st.button("Start CPR Training"):
        st.session_state.started = True
else:
    if st.session_state.step < len(steps):
        show_step(steps[st.session_state.step])

        col1, col2, col3 = st.columns([1, 1, 1])

        with col1:
            if st.button("⬅️ Back") and st.session_state.step > 0:
                st.session_state.step -= 1
        with col2:
            if st.button("🔁 Restart"):
                st.session_state.step = 0
                st.session_state.started = False
        with col3:
            if st.button("➡️ Next") and st.session_state.step < len(steps) - 1:
                st.session_state.step += 1
            elif st.session_state.step == len(steps) - 1 and st.button("✅ Finish"):
                st.session_state.step += 1
    else:
        st.success("🎉 You have completed the CPR training process. Well done!")
        if st.button("🔄 Restart Training"):
            st.session_state.step = 0
            st.session_state.started = False

st.markdown("---")
st.caption("This training tool is for educational use. Always follow official CPR certification courses for real emergencies.")
st.markdown("For more information, visit [CPR Guidelines](https://www.redcross.org/take-a-class/cpr).")