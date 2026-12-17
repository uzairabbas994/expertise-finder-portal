import streamlit as st
from google import genai

MODEL = "gemini-3.5-flash-lite"

if "GEMINI_API_KEY" not in st.secrets:
    st.error("API key not found. Add GEMINI_API_KEY in the app's Secrets.")
    st.stop()

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

st.title("Expertise Finder")
text = st.text_area("Describe your issue or project")

if st.button("Find"):
    try:
        reply = client.models.generate_content(model=MODEL, contents=text)
        st.write(reply.text)
    except Exception as e:
        st.error(f"AI service error: {e}")
