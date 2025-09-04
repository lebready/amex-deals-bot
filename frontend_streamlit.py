import streamlit as st
from PIL import Image
import subprocess
import json
import sys
import os

# Load your logo from downloads folder
logo_path = os.path.join(os.path.dirname(__file__), 'amex_logo.png')
logo = Image.open(logo_path)

# Helper function to convert image to base64
def image_to_base64(image):
    import io
    import base64
    buffered = io.BytesIO()
    image.save(buffered, format="PNG")
    return base64.b64encode(buffered.getvalue()).decode()

# Custom CSS
st.markdown(
    """
    <style>
    .navbar {
        height: 80px;
        background-color: #ffffff;
        display: flex;
        align-items: center;
        padding: 0 30px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        position: sticky;
        top: 0;
        z-index: 100;
        margin: -35px -35px 30px -35px;
    }
    .nav-items-container {
        display: flex;
        margin-left: 40px;
        height: 100%;
        align-items: center;
    }
    .nav-item {
        margin-right: 30px;
        color: #006fcf;
        font-family: Arial, sans-serif;
        font-size: 16px;
        font-weight: 400;
        cursor: default;
        height: 100%;
        display: flex;
        align-items: center;
        position: relative;
    }
    .nav-item.rewards::after {
        content: "";
        position: absolute;
        bottom: 0;
        left: 0;
        width: 100%;
        height: 3px;
        background-color: #006fcf;
        border-radius: 2px 2px 0 0;
    }
    .smaller-title {
        font-size: 24px !important;
        margin-bottom: 20px !important;
    }
    .question-box-container {
        border: 1px solid #ddd;
        border-radius: 8px;
        padding: 20px;
        margin-top: 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.1);
    }
    .question-box-container .stTextArea textarea {
        padding: 8px;
    }
    .stButton>button {
        background-color: #006fcf !important;
        color: white !important;
        border: none;
        border-radius: 4px;
        padding: 0.5rem 1rem;
        font-weight: 500;
        transition: all 0.2s;
    }
    .stButton>button:hover {
        background-color: #005bb7 !important;
        color: white !important;
    }
    .custom-output {
        background-color: rgba(0, 111, 207, 0.1) !important;
        color: #006fcf !important;
        border-radius: 8px;
        padding: 1rem;
        margin-top: 1rem;
        border-left: 4px solid #006fcf;
    }
    .stNumberInput input {
        padding: 8px !important;
        margin-bottom: 15px !important;
    }
    .stNumberInput label {
        font-weight: 500 !important;
        color: #006fcf !important;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Navigation bar
st.markdown(
    f"""
    <div class="navbar">
        <img src="data:image/png;base64,{image_to_base64(logo)}" height="40">
        <div class="nav-items-container">
            <div class="nav-item">My Account</div>
            <div class="nav-item">Cards</div>
            <div class="nav-item">Travel</div>
            <div class="nav-item">Insurance</div>
            <div class="nav-item rewards">Rewards</div>
            <div class="nav-item">Business</div>
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

st.markdown('<p class="smaller-title">AMEX Rewards Assistant</p>', unsafe_allow_html=True)

# User ID input
user_id = st.text_input("Enter your User ID:", value="", key="user_id")

# Initialize empty container for displaying prior conversations
chat_container = st.container()

# Display chat history
chat_history = []
history_path = ""
if user_id and user_id.isdigit():
    history_path = os.path.join("chat_history", f"{user_id}.json")
    if os.path.exists(history_path):
        with open(history_path, 'r') as f:
            chat_history = json.load(f)

if chat_history:
    with chat_container:
        st.subheader("Previous Conversations")
        for entry in chat_history[-3:]:
            st.markdown(f"""
            <div style="margin-bottom: 1rem;">
                <div style="background-color:#f1f1f1; padding:10px; border-radius:8px;"><b>User:</b> {entry["user"]}</div>
                <div style="background-color:#e0f0ff; padding:10px; border-radius:8px; margin-top:4px;"><b>Assistant:</b> {entry["response"]}</div>
            </div>
            """, unsafe_allow_html=True)

# Query input and button should come after history
query_container = st.container()
response_container = st.container()

with query_container:
    user_question = st.text_area(
        label="How can I help you maximise your rewards today?",
        label_visibility="collapsed",
        placeholder="How can I help you maximise your rewards today?",
        height=100
    )
    submitted = st.button("Get Rewards Recommendations")

# Now handle the backend call and display response after query section
if submitted:
    if user_question and user_id:
        if not user_id.isdigit():
            st.warning("User ID must contain only numbers")
        else:
            with st.spinner('Finding the best rewards for you...'):
                try:
                    test_script = os.path.join(os.path.dirname(__file__), 'backend_pipeline.py')
                    result = subprocess.run(
                        [sys.executable, test_script, user_id, user_question],
                        capture_output=True,
                        text=True
                    )

                    if result.returncode == 0:
                        with response_container:
                            st.markdown(
                                f'<div class="custom-output">{result.stdout}</div>', 
                                unsafe_allow_html=True
                            )
                    else:
                        st.error(f"Error processing your request: {result.stderr}")
                except Exception as e:
                    st.error(f"An error occurred: {str(e)}")
    else:
        st.warning("Please enter both your User ID and a question about your rewards.")
