import time
from pathlib import Path

import streamlit as st
import pandas as pd
from google import genai

# Models are tried in order. If one is busy or retired, change these names.
MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]

# Folders in the GitHub repo (teammates edit the files inside, not this code)
BASE_DIR = Path(__file__).parent
GUIDES_DIR = BASE_DIR / "guides"            # troubleshooting guides (.md or .txt)
PROMPT_FILE = BASE_DIR / "prompts" / "main_prompt.txt"
DATA_DIR = BASE_DIR / "data"                # staff.csv and projects.csv

st.set_page_config(page_title="IT Support & Expertise Finder", page_icon="🔎")

if "GEMINI_API_KEY" not in st.secrets:
    st.error("API key not found. Add GEMINI_API_KEY in the app's Secrets.")
    st.stop()

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])


def load_guides():
    """Read every .md/.txt file in the guides folder and join them."""
    files = sorted(list(GUIDES_DIR.glob("*.md")) + list(GUIDES_DIR.glob("*.txt")))
    if not files:
        raise FileNotFoundError(f"No guide files found in {GUIDES_DIR.name}/")
    return "\n\n".join(f.read_text(encoding="utf-8").strip() for f in files)


try:
    staff = pd.read_csv(DATA_DIR / "staff.csv")
    projects = pd.read_csv(DATA_DIR / "projects.csv")
    guides_text = load_guides()
    prompt_template = PROMPT_FILE.read_text(encoding="utf-8")
except Exception as e:
    st.error(f"Could not load the data, guides or prompt files: {e}")
    st.stop()


def ask_ai(prompt):
    """Try each model, retrying briefly when the service is busy."""
    last_error = None
    for model in MODELS:
        for attempt in range(3):
            try:
                reply = client.models.generate_content(model=model, contents=prompt)
                return reply.text
            except Exception as e:
                last_error = e
                msg = str(e)
                if "503" in msg or "UNAVAILABLE" in msg or "429" in msg:
                    time.sleep(2 * (attempt + 1))
                    continue
                break
    raise RuntimeError(last_error)


SAMPLES = {
    "Type your own": "",
    "Laptop internet not working": "My laptop is connected to Wi-Fi but websites will not open.",
    "Outlook not working": "Outlook keeps saying disconnected and I cannot send email.",
    "App or website error": "A company web app shows an error when I try to log in.",
    "New customer portal project": "We need to build a customer portal in 3 weeks with a database, a web server and user login.",
}

st.title("🔎 IT Support & Expertise Finder")
st.caption("Demo with made-up data. Suggestions only; a person decides.")

choice = st.selectbox("Sample requests", list(SAMPLES.keys()))
text = st.text_area("Describe your issue or project", value=SAMPLES[choice], height=120)
col1, col2 = st.columns(2)
name = col1.text_input("Your name (optional)")
dept = col2.text_input("Department / location (optional)")
error_text = st.text_input("Exact error message or code (if any)")

if st.button("Find"):
    if not text.strip():
        st.warning("Please describe your issue or project first.")
    else:
        with st.spinner("Working on it..."):
            try:
                prompt = (
                    prompt_template.replace("GUIDE_HERE", guides_text)
                    .replace("STAFF_HERE", staff.to_csv(index=False))
                    .replace("PROJECTS_HERE", projects.to_csv(index=False))
                    .replace("NAME_HERE", name or "[your name]")
                    .replace("DEPT_HERE", dept or "[your department]")
                    .replace("ERROR_HERE", error_text or "none")
                    .replace("REQUEST_HERE", text)
                )
                answer = ask_ai(prompt)
                if "===EMAIL===" in answer:
                    main, email = answer.split("===EMAIL===", 1)
                else:
                    main, email = answer, ""
                st.markdown(main.strip())
                if email.strip():
                    st.subheader("📧 Email to IT Support")
                    try:
                        st.code(email.strip(), language=None, wrap_lines=True)
                    except TypeError:
                        st.text_area("Email", email.strip(), height=320)
                    st.caption(
                        "Use the copy icon. Delete any step you did not actually try before sending."
                    )
            except Exception as e:
                st.error(
                    f"The AI service is busy or unavailable. Please try again in a minute. ({e})"
                )
