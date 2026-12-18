import streamlit as st
import pandas as pd
from google import genai

MODEL = "gemini-3.5-flash-lite"

st.set_page_config(page_title="Expertise Finder", page_icon="🔎")

if "GEMINI_API_KEY" not in st.secrets:
    st.error("API key not found. Add GEMINI_API_KEY in the app's Secrets.")
    st.stop()

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])

try:
    staff = pd.read_csv("data/staff.csv")
    projects = pd.read_csv("data/projects.csv")
except Exception as e:
    st.error(f"Could not load data files: {e}")
    st.stop()

SAMPLES = {
    "Type your own": "",
    "Office Wi-Fi keeps dropping": "Our office Wi-Fi keeps dropping several times a day.",
    "New customer portal": "We need to build a customer portal in 3 weeks with a database, a web server and user login.",
    "Server backup problem": "Our virtual machine backups are failing every night.",
}

PROMPT = """You are an internal expertise finder. Use ONLY the staff and project data below.
Never invent people or projects.

STAFF:
{staff}

PAST PROJECTS:
{projects}

REQUEST:
{request}

Answer with these sections:
1. Best person and a backup for each relevant department. For each, give the evidence
   (the skill or past project that matches) and their workload %.
   If the best person is above 75% workload, say so and favour the backup.
2. Suggested technologies.
3. Setup checklist (for example web server, database, cache, SSL, backups,
   monitoring, access control). Include items people often forget.
4. If the data does not cover the request, say what is missing instead of guessing.
Keep it short and use clear headings."""

st.title("🔎 Expertise Finder")
st.caption("Demo with made-up data. Suggestions only; a manager decides.")

choice = st.selectbox("Sample requests", list(SAMPLES.keys()))
text = st.text_area("Describe your issue or project", value=SAMPLES[choice], height=120)

if st.button("Find"):
    if not text.strip():
        st.warning("Please describe your issue or project first.")
    else:
        with st.spinner("Searching staff and past projects..."):
            try:
                prompt = PROMPT.format(
                    staff=staff.to_csv(index=False),
                    projects=projects.to_csv(index=False),
                    request=text,
                )
                reply = client.models.generate_content(model=MODEL, contents=prompt)
                st.markdown(reply.text)
            except Exception as e:
                st.error(f"AI service error: {e}")

with st.expander("View staff data"):
    st.dataframe(staff)
