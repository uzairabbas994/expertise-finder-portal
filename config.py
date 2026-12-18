"""Settings only. Change models, folders and sample requests here."""
from pathlib import Path

BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"                      # staff.csv, projects.csv, tech_checklists.json
GUIDES_DIR = BASE_DIR / "guides"                  # troubleshooting guides (.md / .txt)
PROMPT_FILE = BASE_DIR / "prompts" / "main_prompt.txt"
CHECKLISTS_FILE = DATA_DIR / "tech_checklists.json"

# Models are tried in order. If one is busy or retired, change these names.
AI_MODELS = ["gemini-3.5-flash-lite", "gemini-3.8-flash"]
MAX_RETRIES = 3

# The prompt file tells the AI to write this line before the email.
EMAIL_MARKER = "===EMAIL==="

SAMPLES = {
    "Type your own": "",
    "Laptop internet not working": "My laptop is connected to Wi-Fi but websites will not open.",
    "Outlook not working": "Outlook keeps saying disconnected and I cannot send email.",
    "App or website error": "A company web app shows an error when I try to log in.",
    "New customer portal project": "We need to build a customer portal in 3 weeks with a database, a web server and user login.",
}
