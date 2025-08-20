import streamlit as st
import google.generativeai as genai
import time

# ───── Hide Streamlit Default Elements ───── #
st.markdown("""
<style>
#MainMenu {visibility: hidden;}
footer {visibility: visible;}
.css-1d391kg {display: none;}
.css-18e3th9 {padding-left: 0px;}
</style>
""", unsafe_allow_html=True)

# ───── Gemini API Setup ───── #
genai.configure(api_key="AIzaSyCBsqO-JTWqEskdL0QEOVLMhr8r-ECae3A")
if "chat_session" not in st.session_state:
    model = genai.GenerativeModel("models/gemini-2.5-pro")
    st.session_state.chat_session = model.start_chat()

# ───── Streamlit Config ───── #
st.set_page_config(layout="wide", page_title="LegalEasy - Legal ChatBot")

# ───── CSS Styling ───── #
st.markdown("""
<style>
.nav-link {
    color: white !important;
    text-decoration: none !important;
    transition: color 0.3s ease;
}
.nav-link:hover {
    color: #B79347 !important;
}
.login-btn {
    background-color: #B79347;
    border: none;
    padding: 8px 16px;
    font-weight: bold;
    border-radius: 5px;
    cursor: pointer;
    color: white;
    transition: background-color 0.3s ease, color 0.3s ease;
}
.login-btn:hover {
    background-color: white;
    color: #B79347;
}
</style>
""", unsafe_allow_html=True)

# ───── Navbar ───── #
st.markdown("""
<header style="display: flex; justify-content: space-between; align-items: center; background-color: #06061C; color: white; padding: 15px 2rem;">
    <div style="font-size: 24px; font-weight: bold;">⚖️ LegalEasy</div>
    <nav style="display: flex; gap: 20px;">
    </nav>
</header>
""", unsafe_allow_html=True)

# ───── Title ───── #
st.title("🧑‍⚖ Legal ChatBot (Ask Anything Legal)")

# ───── Chat State Setup ───── #
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "👋 Hello! I can answer your questions about Indian law, IPC sections, land disputes, contracts, crimes, and more. What would you like to know?"}
    ]

# ───── Show All Previous Messages ───── #
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ───── User Chat Input ───── #
if user_input := st.chat_input("Ask a legal question..."):
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    # Context + Legal Filter
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        full_response = ""
        with st.spinner("🤖💬"):
            # Send only latest input — context is stored automatically in chat_session
            legal_check_prompt = f"""
You are a legal assistant. If the user's latest question is NOT legal-related 
(contracts, IPC, property, crime, labor law, consumer rights, etc.), 
reply only with:
"❌ Please ask a legal-related question (contracts, IPC, property, crime, etc.)"
Otherwise, answer in clear, plain English.
User: {user_input}
"""
            response = st.session_state.chat_session.send_message(legal_check_prompt)
            if response.candidates and response.candidates[0].content.parts:
                text = response.candidates[0].content.parts[0].text
                for chunk in text.split():
                    full_response += chunk + " "
                    time.sleep(0.03)
                    message_placeholder.markdown(full_response + "▌")
                message_placeholder.markdown(full_response)
            else:
                full_response = "❌ Gemini failed to respond."
                st.error(full_response)

    st.session_state.messages.append({"role": "assistant", "content": full_response})

# ───── Sticky Footer ───── #
st.markdown("""
<style>
.footer {
    position: fixed;
    left: 0;
    bottom: 0;
    width: 100%;
    background-color: #06061C;
    color: gold;
    text-align: center;
    padding: 15px 0;
    font-size: 16px;
    z-index: 9999;
}
</style>
<div class="footer">
    &copy; 2025 LegalEasy | Ask Legal AI Powered by Gemini
</div>
""", unsafe_allow_html=True)
