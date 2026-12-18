import time
import streamlit as st
import pandas as pd
from google import genai

# Models are tried in order. If one is busy or retired, change these names.
MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]

st.set_page_config(page_title="IT Support & Expertise Finder", page_icon="🔎")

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

L1_GUIDE = """
INTERNET / WI-FI (Windows laptop or PC):
1. Check Wi-Fi is on, airplane mode is off, and the cable is plugged in. Try another website and another device on the same network.
2. Restart the laptop/PC.
3. Open Command Prompt and run: ipconfig /all (check that an IP address is assigned; 169.254.x.x means no DHCP).
4. Run: ipconfig /release then ipconfig /renew
5. Run: ipconfig /flushdns
6. Run: ping 8.8.8.8 (tests internet) and then ping the default gateway shown in ipconfig (tests local network).
7. Run: nslookup google.com (tests DNS). If ping 8.8.8.8 works but websites do not, it is a DNS problem.
8. Forget and re-join the Wi-Fi network; check whether the VPN is on and try turning it off.
9. If still failing: ask IT to check the network port or access point, the DHCP scope or VLAN, and the adapter driver.

OUTLOOK NOT WORKING:
1. Look at the status bar: Disconnected, Working Offline or Need Password.
2. On the Send/Receive tab, make sure Work Offline is not highlighted.
3. Check the internet works, then test the same mailbox in the web version (Outlook on the web). If the web works, the problem is the Outlook app or profile.
4. Close Outlook fully (check Task Manager) and reopen it. Try Outlook Safe Mode (Windows key + R, type outlook.exe /safe).
5. Check whether the password was recently changed or the account is locked.
6. Note the exact error message or error code.
7. If still failing: ask IT to check the account status, license, mailbox and repair or recreate the Outlook profile.

APP OR WEBSITE NOT WORKING:
1. Note the exact error message, error code and time.
2. Take a screenshot.
3. Try another browser or a private/incognito window, and try another device or network.
4. Clear the browser cache for that site.
5. Check whether other colleagues have the same problem.
6. Note whether it is the desktop app or the web version, and what changed recently.
"""

PROMPT = """You are an internal IT support and expertise assistant. Use ONLY the guide and data below.
Never invent people, projects, commands or error codes.

FIRST-LINE TROUBLESHOOTING GUIDE:
GUIDE_HERE

STAFF DATA:
STAFF_HERE

PAST PROJECTS:
PROJECTS_HERE

USER NAME: NAME_HERE
USER DEPARTMENT OR LOCATION: DEPT_HERE
ERROR MESSAGE FROM USER: ERROR_HERE

USER REQUEST:
REQUEST_HERE

Write your answer in this order with short headings:

## 1. What this looks like
One or two lines on the likely problem type.

## 2. Try these steps first
Pick the problem type in the guide that matches the request. Copy ALL of its steps, in the same order,
with the exact commands. Do not skip, merge or reorder any step. After each step add a short
"Note down:" line saying what the user should record (for example any error message or the IP shown).
If the request is not a support problem (for example a new project), skip to section 3.

## 3. Suggested contact if still not fixed
Say when to escalate. Name the best person and a backup from the staff data, with the matching skill
or past project as evidence and their workload %. If the best person is above 75% workload, favour the backup.
For new projects, also list suggested technologies and a setup checklist including items people often forget.
If the data does not cover the request, say what is missing instead of guessing.

Then write exactly the line ===EMAIL=== and after it an email the user can send to IT support.
The email must start with a line beginning "Subject:" and then contain: a greeting, a short description of
the problem, the error message exactly as given in ERROR MESSAGE FROM USER (if it says none, write
[add error message]), a list of the steps tried (use the steps from section 2), the user's name and
department, and a thanks. Keep it under 150 words. Do not include passwords or secrets in the email."""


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
                    PROMPT.replace("GUIDE_HERE", L1_GUIDE)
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
