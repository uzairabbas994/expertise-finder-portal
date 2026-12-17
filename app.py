import streamlit as st
from groq import Groq

MODEL = "put-current-groq-model-name-here"

if "GROQ_API_KEY" not in st.secrets:
    st.error("API key not found. Add GROQ_API_KEY in the app's Secrets.")
    st.stop()

client = Groq(api_key=st.secrets["GROQ_API_KEY"])

st.title("Expertise Finder")
text = st.text_area("Describe your issue or project")

if st.button("Find"):
    try:
        reply = client.chat.completions.create(
            model=MODEL,
            messages=[{"role": "user", "content": text}],
        )
        st.write(reply.choices[0].message.content)
    except Exception as e:
        st.error(f"AI service error: {e}")
