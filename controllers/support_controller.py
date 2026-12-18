"""CONTROLLER: the logic between the view and the models.
Builds the prompt, asks the AI, and splits the answer into guidance and email."""
from config import EMAIL_MARKER
from models.data_model import KnowledgeBase
from models.schemas import SupportResult, UserRequest


class SupportController:
    def __init__(self, knowledge: KnowledgeBase, ai):
        self.kb = knowledge
        self.ai = ai

    def build_prompt(self, req: UserRequest, extra_guides: str = "") -> str:
        checklists = getattr(self.kb, "checklists_text", "")
        combined_guides = self.kb.guides_text
        if extra_guides.strip():
            combined_guides = (
                f"{combined_guides}\n\n"
                f"--- UPLOADED SUPPORT DOCUMENTS ---\n{extra_guides.strip()}"
            )

        return (
            self.kb.prompt_template.replace("GUIDE_HERE", combined_guides)
            .replace("STAFF_HERE", self.kb.staff_csv())
            .replace("PROJECTS_HERE", self.kb.projects_csv())
            .replace("CHECKLISTS_HERE", checklists)
            .replace("NAME_HERE", req.name or "[your name]")
            .replace("DEPT_HERE", req.department or "[your department]")
            .replace("ERROR_HERE", req.error_message or "none")
            .replace("REQUEST_HERE", req.text)
        )

    def handle(self, req: UserRequest, extra_guides: str = "") -> SupportResult:
        if not req.text.strip():
            raise ValueError("Please describe your issue or project first.")
        answer = self.ai.generate(self.build_prompt(req, extra_guides=extra_guides))
        if EMAIL_MARKER in answer:
            guidance, email = answer.split(EMAIL_MARKER, 1)
        else:
            guidance, email = answer, ""
        return SupportResult(guidance=guidance.strip(), email=email.strip())
