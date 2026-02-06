import streamlit as st
import google.generativeai as genai
import PyPDF2
import plotly.graph_objects as go
import re

# --- CONFIGURATION ---
st.set_page_config(page_title="Interview Ready AI", layout="wide", page_icon="🚀")

# 1. Access Secrets
# This looks into your .streamlit/secrets.toml file automatically
API_KEY = st.secrets.get("GEMINI_API_KEY")

if API_KEY:
    genai.configure(api_key=API_KEY)
    model = genai.GenerativeModel('gemini-2.5-flash')
else:
    st.error("⚠️ API Key not found! Check your secrets.toml file for GEMINI_API_KEY.")
    st.stop()

# --- HELPER FUNCTIONS ---
def extract_text_from_pdf(file):
    reader = PyPDF2.PdfReader(file)
    text = ""
    for page in reader.pages:
        text += page.extract_text()
    return text

def create_gauge(score):
    fig = go.Figure(go.Indicator(
        mode = "gauge+number",
        value = score,
        domain = {'x': [0, 1], 'y': [0, 1]},
        title = {'text': "Readiness Score", 'font': {'size': 24}},
        gauge = {
            'axis': {'range': [0, 100], 'tickwidth': 1},
            'bar': {'color': "#636EFA"},
            'steps': [
                {'range': [0, 50], 'color': "#FF6666"},
                {'range': [50, 80], 'color': "#FFCC66"},
                {'range': [80, 100], 'color': "#66CC99"}],
        }
    ))
    fig.update_layout(height=350, margin=dict(l=30, r=30, t=50, b=30))
    return fig

# --- UI INTERFACE ---
st.title("🎯 AI Interview Readiness Auditor")
st.write("Get a professional audit of your profile in under 2 minutes.")

col_input, col_spacer, col_role = st.columns([2, 0.5, 1.5])

with col_input:
    uploaded_file = st.file_uploader("Upload your Resume (PDF)", type="pdf")

with col_role:
    target_role = st.text_input("Target Job Role", placeholder="e.g. Java Developer")
    github_link = st.text_input("GitHub Profile URL (Optional)")

if uploaded_file and target_role:
    if st.button("Generate My Readiness Report"):
        with st.spinner("🔍 Analyzing your profile DNA..."):
            
            # Extract and analyze
            resume_text = extract_text_from_pdf(uploaded_file)
            
            prompt = f"""
            You are an elite Technical Recruiter. Evaluate this candidate for the role: {target_role}.
            Resume Text: {resume_text}
            GitHub: {github_link}

            Provide a structured report:
            - SCORE: A single number from 0-100.
            - LEVEL: Beginner, Intermediate, or Expert.
            - STRENGTHS: 3 bullet points.
            - GAPS: 3 areas to improve.
            - ACTION_PLAN: 3 immediate steps.
            - TIMELINE: Estimated weeks to become interview-ready.
            """
            
            try:
                response = model.generate_content(prompt).text
                
                # Extract Score using Regex
                score_match = re.search(r"SCORE:\s*(\d+)", response)
                score = int(score_match.group(1)) if score_match else 50
                
                # --- RESULTS DASHBOARD ---
                st.divider()
                res_col1, res_col2 = st.columns([1, 1.5])
                
                with res_col1:
                    st.plotly_chart(create_gauge(score), use_container_width=True)
                    if score >= 80:
                        st.success("🔥 You're nearly ready for the big leagues!")
                    elif score >= 50:
                        st.warning("📈 Good foundation, but some gaps remain.")
                    else:
                        st.error("🚩 Focus on the action plan below to level up.")

                with res_col2:
                    st.subheader("📝 Recruiter's Analysis")
                    # Display the response text cleanly
                    clean_report = response.split("SCORE:")[0] if "SCORE:" in response else response
                    st.markdown(response.replace("SCORE:", "").replace(str(score), ""))
                
                st.balloons() if score > 85 else None
                
            except Exception as e:
                st.error(f"Analysis failed: {e}")

else:
    st.info("💡 Please upload a resume and enter a target role to begin.")