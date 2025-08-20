import streamlit as st
import pandas as pd
import re
import google.generativeai as genai



# ───── Gemini Setup (still here in case you use it later) ───── #
genai.configure(api_key="AIzaSyCBsqO-JTWqEskdL0QEOVLMhr8r-ECae3A")
model = genai.GenerativeModel("models/gemini-2.5-pro")
chat_session = model.start_chat()

# ───── IPC Extractor ───── #
def extract_ipc_sections(text):
  pattern = r'\b(?:IPC\s*Section|Sec\.?|Section|u/s|under\s+section)?\s*(\d{1,4}[A-Za-z]?)\b'
  matches = re.findall(pattern, text, flags=re.IGNORECASE)
  cleaned_matches = [match.strip().upper().replace(" ", "") for match in matches]
  return list(set(cleaned_matches))

# ───── Load & Clean IPC Dataset ───── #
ipc_df = pd.read_csv("backend\\data\\ipc_sections_filled.csv")


# Normalize the section numbers (extract digits + optional letter)
ipc_df['Section_clean'] = ipc_df['Section'].astype(str).str.upper()
ipc_df['Section_clean'] = ipc_df['Section_clean'].str.extract(r'(\d{1,4}[A-Z]?)')[0].str.strip()

valid_ipc_list = ipc_df['Section_clean'].dropna().unique().tolist()

# ───── Streamlit Setup ───── #
st.set_page_config(layout="wide", page_title="LegalEasy - IPC Detector")

# ───── Hide Streamlit Default Elements ───── #
st.markdown("""
  <style>
  #MainMenu {visibility: hidden;}
  footer {visibility: visible !important; background-color: #000; color: gold; text-align: center; padding: 20px; width: 100%; margin-top: 50px;}
  .css-1d391kg {display: none;}
  .css-18e3th9 {padding-left: 0px;}
  </style>
""", unsafe_allow_html=True)

# ───── LegalEasy Navbar ───── #
st.markdown("""
  <style>
    .nav-link {
      color: white !important;
      text-decoration: none !important;
      outline: none !important;
      box-shadow: none !important;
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

  <header>
    <div style="display: flex; justify-content: space-between; align-items: center; background-color: #06061C; color: white; padding: 15px 2rem;">
        <div style="font-size: 24px; font-weight: bold;">⚖️ LegalEasy</div>
      <nav style="display: flex; gap: 20px;">
    </div>
  </header>
""", unsafe_allow_html=True)

# ───── Title Section ───── #
st.title("🧠 AI-Powered IPC Lookup")

# ───── Text Input ───── #
st.markdown("""
  
""", unsafe_allow_html=True)
user_input = st.text_area("Paste a sentence that includes IPC references:", height=200)
st.markdown("</div>", unsafe_allow_html=True)

# ───── Button Logic ───── #
if st.button("🔍 Find the IPC Sections & Show Details"):
  if user_input.strip():
      with st.spinner("Extracting sections..."):
          extracted_sections = extract_ipc_sections(user_input)
          matched_sections = [sec for sec in extracted_sections if sec in valid_ipc_list]
#-------DEBUG PANEL-------#
    # with st.expander("🔎 Debug Info"):
      #    st.write("📤 Extracted from Text:", extracted_sections)
      #   st.write("✅ Valid IPC in CSV (sample):", valid_ipc_list[:20])

      if matched_sections:
          st.success(f"✅ Found IPC sections in dataset: {', '.join(matched_sections)}")
          matched = ipc_df[ipc_df['Section_clean'].isin(matched_sections)]

          if not matched.empty:
              st.subheader("📚 IPC Section Details")
              for _, row in matched.iterrows():
                  st.markdown(f"""
                      <div style="background-color: #ffffff; padding: 20px; margin-bottom: 15px; border-left: 6px solid #4b6cb7; border-radius: 8px; box-shadow: 0 0 6px rgba(0,0,0,0.05);">
                          <h4>⚖ Section {row['Section']} — {row['Offense']}</h4>
                          <p><strong>📌 Punishment:</strong> {row['Punishment']}</p>
                          <p><strong>📖 Description:</strong> {row['Description']}</p>
                      </div>
                  """, unsafe_allow_html=True)
          else:
              st.warning("Sections found but not matched in dataset.")
      else:
          st.error("❌ No matching IPC sections from your dataset were found in input.")
  else:
      st.warning("⚠ Please paste some text first.")

# ───── Footer ───── #

st.markdown("""
  <footer>
      <p>&copy; 2025 LegalEasy</p>
  </footer>
""", unsafe_allow_html=True)

