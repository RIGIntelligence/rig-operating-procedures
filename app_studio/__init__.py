"""RIG App Studio — D3-RIG-APP-STUDIO-V1.

Replit/Bolt-class scaffold runner.
Stack: Vite + TypeScript + Tailwind.
Route: Paperclip /studios/app
Hermes skill: /rig-app-studio
"""
from .agents.spec_parser import AppSpec
from .agents.spec_parser import parse as parse_spec
from .studio import AppStudio

__all__ = ["AppStudio", "parse_spec", "AppSpec"]
