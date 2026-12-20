# expertise-finder-portal
Internal Expertise Finder &amp; Project Planning Portal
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
