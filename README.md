# expertise-finder-portal
Internal Expertise Finder &amp; Project Planning Portal
# Internal Expertise Finder & Project Planning Portal

AI-assisted first-line IT support and expert matching for internal teams.
Built for the Pak Angels GenAI & Agentic AI Training (Cohort 12) Mid Hackathon.

**Live app:** (https://expertise-finder-app-madgwmgi8wvxp9hhmvwpga.streamlit.app/)

## The problem

Employees lose time asking around "who has solved this before?", and IT teams are
buried in repetitive L1 issues (Wi-Fi, Outlook, app errors). Projects also get
delayed because setup items are forgotten each time.

## What it does

1. **Technical Support:** Describe an issue and get step-by-step troubleshooting,
   the best-matched specialist plus a backup (based on workload), and a
   ready-to-send escalation email.
2. **Upload Support Document:** Authorized staff add Word, PDF, or CSV guides that
   the assistant then uses.
3. **Team Workload & Availability:** Color-coded workload cards
   (`available`, `busy`, `overloaded`) from the staff data.

## Architecture

```mermaid
flowchart TB
  U["User in browser"] --> A
  subgraph ST["Streamlit Community Cloud (free)"]
    A["app.py<br/>entry point, session state"] --> V["View<br/>main_view.py"]
    V --> C["Controller<br/>support_controller.py"]
    C --> M["Model<br/>data_model, ai_model,<br/>doc_uploader, guide_writer"]
  end
  GH["GitHub repo<br/>public source code"] -->|"auto-deploy"| ST
  M <-->|"read and write"| K[("Knowledge files<br/>guides, data, prompts")]
  M -->|"prompt and answer"| G["Gemini API<br/>key in st.secrets"]

  classDef view fill:#0f766e,stroke:#5eead4,color:#fff
  classDef ctrl fill:#6d28d9,stroke:#c4b5fd,color:#fff
  classDef model fill:#c2410c,stroke:#fdba74,color:#fff
  class V view
  class C ctrl
  class M model
```

The project follows an MVC pattern: the **View** draws the screen, the
**Controller** builds the prompt and handles the answer, and the **Model** loads
files and talks to the AI.

## Tech stack (free and open source only)

Python, Streamlit, pandas, python-docx, pypdf, Google Gemini API (free tier),
GitHub, Streamlit Community Cloud.

## Project structure

```
app.py                      # entry point and session state
config.py                   # settings
controllers/
  support_controller.py     # prompt building, access checks, answer handling
models/
  data_model.py             # staff/project data loading & workload logic
  ai_model.py               # Gemini API client
  doc_uploader.py           # document parsing/upload handling
  guide_writer.py           # guide updates and knowledge writes
views/
  main_view.py              # Streamlit UI screens and cards
data/                       # staff.csv, projects.csv (made-up sample data)
guides/                     # troubleshooting guides (editable by teammates)
prompts/                    # main prompt template
```

## Run it yourself

1. Install packages: `pip install -r requirements.txt`
2. Create `.streamlit/secrets.toml` with `GEMINI_API_KEY = "your-key"`
   (this file is git-ignored, never commit it).
3. Run: `streamlit run app.py`

## Limits and security notes

- All staff and project data is **sample data**.
- The staff-name check is a **demo access gate**, not real authentication.
  A production version would use company sign-in (SSO).
- Uploaded guides are treated as reference text only. Free-tier AI usage has
  rate limits, so very busy periods may show a retry message.
- The AI only suggests; a person decides.

## Team

| Name | Role |
|---|---|
| Uzair Abbas | Technical lead / builder |
| GUl Suma | PMO |
| Kouser Zamman | Compliance |
| Israr Ahmad | VoIP engineer |

## Roadmap (final hackathon)

Multi-agent workflow (triage, staffing and vendor-intake agents), project
planner with headcount rules, and structured exports.
