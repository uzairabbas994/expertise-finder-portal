"""Entry point. Connects the Model, View and Controller. Run by Streamlit."""
import streamlit as st

import config
from controllers.support_controller import SupportController
from models.ai_model import AIClient
from models.data_model import load_knowledge_base
from views import main_view

st.set_page_config(
    page_title="IT Support & Expertise Finder",
    page_icon="🔎",
    layout="wide",
)

if active_mode == "upload":
    main_view.render_upload_section(controller.kb.staff, config.GUIDES_DIR)

if "GEMINI_API_KEY" not in st.secrets:
    st.error("API key not found. Add GEMINI_API_KEY in the app's Secrets.")
    st.stop()


@st.cache_resource
def build_controller() -> SupportController:
    knowledge = load_knowledge_base(
        config.DATA_DIR,
        config.GUIDES_DIR,
        config.PROMPT_FILE,
        getattr(config, "CHECKLISTS_FILE", None),
    )
    ai = AIClient(st.secrets["GEMINI_API_KEY"], config.AI_MODELS, config.MAX_RETRIES)
    return SupportController(knowledge, ai)


try:
    controller = build_controller()
except Exception as e:  # noqa: BLE001
    st.error(f"Could not load the data, guides or prompt files: {e}")
    st.stop()

main_view.render_hero_and_workload(controller.kb.staff)
active_mode = main_view.render_portal_cards()

if active_mode == "upload":
    main_view.render_upload_section(controller.kb.staff)
else:
    main_view.render_header()
    request = main_view.read_user_input(config.SAMPLES)

    if request is not None:
        extra_guides = "\n\n".join(st.session_state.get("uploaded_docs", {}).values())
        try:
            with st.spinner("Working on it..."):
                result = controller.handle(request, extra_guides=extra_guides)
            main_view.render_result(result)
        except ValueError as e:
            main_view.render_warning(str(e))
        except Exception as e:  # noqa: BLE001
            main_view.render_error(
                f"The AI service is busy or unavailable. Please try again in a minute. ({e})"
            )
