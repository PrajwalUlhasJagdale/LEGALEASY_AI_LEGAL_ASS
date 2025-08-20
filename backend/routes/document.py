import streamlit as st
import pandas as pd
import re
import tempfile
import os
from PIL import Image
from pdf2image import convert_from_path
import pytesseract
import google.generativeai as genai


pytesseract.pytesseract.tesseract_cmd ='C:\\Program Files\\Tesseract-OCR\\tesseract.exe'

# ──────────────────────────────🔐 Gemini API Setup ────────────────────────────── #
genai.configure(api_key="AIzaSyCBsqO-JTWqEskdL0QEOVLMhr8r-ECae3A")
model = genai.GenerativeModel(model_name="models/gemini-2.5-pro")
chat_session = model.start_chat()
poppler_path = r"C:\poppler\Library\bin"

# ─────────────────────────────📄 Load IPC CSV──────────────────────────────────── #
ipc_df = pd.read_csv("backend\\data\\ipc_sections_filled.csv")

# ───────────────────────🔍 IPC Extraction Function────────────────────────────── #
def extract_ipc_sections(text):
    pattern = r'\b(?:IPC\s*Section|Sec\.?|Section|u/s|under\s+section)\s*(\d{1,4}[A-Za-z]?)\b'
    matches = re.findall(pattern, text, flags=re.IGNORECASE)
    return list(set([match.strip().upper() for match in matches]))

# ───────────────────────🧾 OCR Function────────────────────────────────────────── #
def extract_text_from_file(file):
    ext = file.name.split(".")[-1].lower()
    if ext == "pdf":
        with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(file.read())
            tmp_path = tmp.name
        images = convert_from_path(tmp_path, poppler_path = r"C:\poppler\Library\bin")
        text = ""
        for img in images:
            text += pytesseract.image_to_string(img, lang='eng')
        os.unlink(tmp_path)
        return text
    else:
        img = Image.open(file)
        return pytesseract.image_to_string(img, lang='eng')

# ──────────────────────────────⚙ Page Config────────────────────────────────── #
st.set_page_config(layout="wide", page_title="LegalEasy - Upload Legal Document")

# ───────────────────────────────🎨 Custom CSS──────────────────────────────────── #
st.markdown("""
<style>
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
</style>
""", unsafe_allow_html=True)

# ───────────────────────────────🧭 Navbar──────────────────────────────────────── #
st.markdown("""
<header style="display: flex; justify-content: space-between; align-items: center; background-color: #06061C; color: white; padding: 15px 2rem;">
        <div style="font-size: 24px; font-weight: bold;">⚖️ LegalEasy</div>
    <nav style="display: flex; gap: 20px;">
        
</header>
""", unsafe_allow_html=True)

# ───────────────────────📤 Upload Section─────────────────────────────────────── #
st.title("Upload Your Legal Document")

uploaded_file = st.file_uploader("Upload a PDF or Image", type=["pdf", "jpg", "jpeg", "png"])
extracted_text = ""

if uploaded_file:
    try:
        with st.spinner("🔍 Extracting text..."):
            extracted_text = extract_text_from_file(uploaded_file)
        st.session_state.uploaded_text = extracted_text
        st.success("✅ Text extracted successfully!")
    except Exception as e:
        st.error(f"❌ Error: {e}")

# ───────────────────────📃 Display & Analysis──────────────────────────────────── #
if "uploaded_text" in st.session_state:
    ocr_text = st.session_state.uploaded_text
    st.subheader("📃 Extracted Text:")
    st.text_area("Extracted", value=ocr_text, height=300, disabled=True)

    ipc_matches = extract_ipc_sections(ocr_text)
    if ipc_matches:
        st.markdown(f"🔎 Matched IPC Sections: {', '.join(ipc_matches)}")
    else:
        st.markdown("🔎 No IPC sections found.")

    matched_df = ipc_df[ipc_df['Section'].astype(str).str.upper().str.replace(" ", "")
                        .isin([m.replace(" ", "") for m in ipc_matches])]

    if not matched_df.empty:
        st.subheader("📚 IPC Details")
        for _, row in matched_df.iterrows():
            st.markdown(f"Section {row['Section']} — {row['Offense']}")
            st.markdown(f"Punishment: {row['Punishment']}")
            st.markdown(f"{row['Description']}")
            st.markdown("---")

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
        with st.spinner("Generating summary..."):
            response = chat_session.send_message(summary_prompt)
            st.session_state.summary = response.text

    if st.session_state.get("summary"):
        st.markdown("### 📄 Gemini AI Summary:")
        st.write(st.session_state.summary)

# ─────────────────────────────📌 Sticky Footer────────────────────────────────── #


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
        &copy; 2025 LegalEasy | Made with ⚖ for legal clarity
    </div>
""", unsafe_allow_html=True)

