"""CONTROLLER: the logic between the view and the models.
Builds the prompt, asks the AI, and splits the answer into guidance and email."""
from config import EMAIL_MARKER
from models.data_model import KnowledgeBase
from models.schemas import SupportResult, UserRequest


class SupportController:
    def __init__(self, knowledge: KnowledgeBase, ai):
        self.kb = knowledge
        self.ai = ai

    def build_prompt(self, req: UserRequest) -> str:
        checklists = getattr(self.kb, "checklists_text", "")
        return (
            self.kb.prompt_template.replace("GUIDE_HERE", self.kb.guides_text)
            .replace("STAFF_HERE", self.kb.staff_csv())
            .replace("PROJECTS_HERE", self.kb.projects_csv())
            .replace("CHECKLISTS_HERE", checklists)
            .replace("NAME_HERE", req.name or "[your name]")
            .replace("DEPT_HERE", req.department or "[your department]")
            .replace("ERROR_HERE", req.error_message or "none")
            .replace("REQUEST_HERE", req.text)
        )

    def handle(self, req: UserRequest) -> SupportResult:
        if not req.text.strip():
            raise ValueError("Please describe your issue or project first.")
        answer = self.ai.generate(self.build_prompt(req))
        if EMAIL_MARKER in answer:
            guidance, email = answer.split(EMAIL_MARKER, 1)
        else:
            guidance, email = answer, ""
        return SupportResult(guidance=guidance.strip(), email=email.strip())
