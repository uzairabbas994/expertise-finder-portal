"""Simple data containers passed between the view and the controller."""
from dataclasses import dataclass


@dataclass
class UserRequest:
    text: str
    name: str = ""
    department: str = ""
    error_message: str = ""


@dataclass
class SupportResult:
    guidance: str      # steps and suggested contact
    email: str = ""    # ready-to-send email for IT support
