import streamlit as st
import pandas as pd
import re
import google.generativeai as genai


# Gemini API setup
genai.configure(api_key="AIzaSyCBsqO-JTWqEskdL0QEOVLMhr8r-ECae3A")
model = genai.GenerativeModel(model_name="models/gemini-2.5-pro")
chat_session = model.start_chat()

# Load your IPC data CSV
ipc_df = pd.read_csv("backend\\data\\ipc_sections_filled.csv")


# Extract IPC function
def extract_ipc_sections(text):
    pattern = r'\b(?:IPC\s*Section|Sec\.?|Section|u/s|under\s+section)\s*(\d{1,4}[A-Za-z]?)\b'
    matches = re.findall(pattern, text, flags=re.IGNORECASE)
    cleaned_matches = [match.strip().upper() for match in matches]
    return list(set(cleaned_matches))

# Streamlit page config
st.set_page_config(layout="wide", page_title="LegalEasy - Paste Text")

# Custom CSS
st.markdown("""<style>
    #MainMenu {visibility: hidden;}
    footer {visibility: visible;}
    .css-1d391kg {display: none;}
    .css-18e3th9 {padding-left: 0px;}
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
    @keyframes bounceFade {
        0% { transform: scale(1); opacity: 1; }
        50% { transform: scale(1.05); opacity: 0.9; }
        100% { transform: scale(1); opacity: 1; }
    }
    .stButton > button {
        background-color: white !important;
        color: black !important;
        border: 2px solid black !important;
        border-radius: 6px !important;
        font-weight: bold;
        padding: 10px 20px;
        transition: all 0.3s ease;
        font-size: 16px;
    }
    div[data-testid="column"]:nth-of-type(1) > div > button:hover {
        background-color: white !important;
        color: #28a745 !important;
        border-color: #28a745 !important;
        animation: bounceFade 0.4s ease;
    }
    div[data-testid="column"]:nth-of-type(3) > div > button:hover {
        background-color: white !important;
        color: #dc3545 !important;
        border-color: #dc3545 !important;
        animation: bounceFade 0.4s ease;
    }
</style>""", unsafe_allow_html=True)

# Session setup
if "legal_text" not in st.session_state:
    st.session_state.legal_text = ""

def clear_text():
    st.session_state.legal_text = ""

# Navbar
st.markdown("""
<header style="display: flex; justify-content: space-between; align-items: center; background-color: #06061C; color: white; padding: 15px 2rem;">
    <div style="font-size: 24px; font-weight: bold;">⚖️ LegalEasy</div>
    <nav style="display: flex; gap: 20px;">
        
</header>
""", unsafe_allow_html=True)

# Title & Text Area
st.title("Paste Your Legal Text")
st.text_area("Paste your legal text here", value=st.session_state.legal_text, height=300, key="legal_text", label_visibility="collapsed")

# Buttons layout
col1, col2, col3 = st.columns([1, 6, 1])
ocr_text = ""

with col1:
    submit_btn = st.button("✅ Submit")

with col3:
    st.button("❌ Clear", on_click=clear_text)

# Logic after submission
# Handle Submit
if submit_btn:
    if st.session_state.legal_text.strip():
        st.session_state.submitted_text = st.session_state.legal_text.strip()
        st.session_state.ipc_matches = extract_ipc_sections(st.session_state.submitted_text)
        st.session_state.summary = None  # Clear any previous summary
        st.success("Text submitted!")
    else:
        st.warning("Please paste some text before submitting.")

# Display after submission
if "submitted_text" in st.session_state:
    ocr_text = st.session_state.submitted_text
    st.subheader("📃 Extracted Text:")
    st.text_area("Extracted", value=ocr_text, height=300, disabled=True)

    ipc_matches = st.session_state.get("ipc_matches", [])
    if ipc_matches:
        highlighted = ", ".join(f"**{x}**" for x in ipc_matches)
        st.markdown(f"🔎 **Matched IPC Sections:** {highlighted}")
    else:
        st.markdown("🔎 **No direct IPC match found.**")

    matched_df = ipc_df[ipc_df['Section'].astype(str).str.upper().str.replace(" ", "")
                        .isin([m.replace(" ", "") for m in ipc_matches])]

    if not matched_df.empty:
        st.subheader("📚 Relevant IPC Sections Details:")
        for _, row in matched_df.iterrows():
            st.markdown(f"**Section {row['Section']}** — {row['Offense']}")
            st.markdown(f"*Punishment:* {row['Punishment']}")
            st.markdown(f"{row['Description']}")
            st.markdown("---")

    # Summary button
    if st.button("🧠 Generate Summary"):
        summary_prompt = f"""
You are a helpful assistant that summarizes legal documents in very concise, clear bullet points.
Use simple language anyone can understand. Keep it short and to the point.
Only summarize what the document says — reference IPC clearly mentioned.
Keep it between 200 to 600 words. If IPC is mentioned in the text, give a 2 line explanation what the IPC sections mean.
Document Content:
{ocr_text}

Summary:
"""
        with st.spinner("Generating Your Summary..."):
            response = chat_session.send_message(summary_prompt)
        st.session_state.summary = response.text

    # Display Summary if exists
    if st.session_state.get("summary"):
        st.markdown("### 📄 Gemini AI Summary:")
        st.write(st.session_state.summary)

# Sticky Footer at Bottom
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
        &copy; 2025 LegalEasy | Made with ⚖️ for legal clarity
    </div>
""", unsafe_allow_html=True)
