"""App Studio Tool Registry — Phase 4"""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict, model_validator

REGISTRY = {
    "file_write": {
        "accepted_flags": {"path", "content"},
        "requires_approval": False,
    },
    "file_read": {
        "accepted_flags": {"path"},
        "requires_approval": False,
    },
    "subprocess_npm": {
        "accepted_flags": {"command", "cwd", "timeout"},
        "requires_approval": False,
    },
    "subprocess_vite": {
        "accepted_flags": {"command", "cwd"},
        "requires_approval": False,
    },
    "generate_proof": {
        "accepted_flags": {"artifact_path", "sources", "gates"},
        "requires_approval": False,
    },
}


class ToolCall(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)
    tool_name: str
    flags: dict = {}

    @model_validator(mode="after")
    def validate(self):
        if self.tool_name not in REGISTRY:
            raise ValueError(f"Tool '{self.tool_name}' not registered. Available: {list(REGISTRY.keys())}")
        allowed = REGISTRY[self.tool_name].get("accepted_flags", set())
        for flag in self.flags:
            if flag not in allowed:
                raise ValueError(f"Flag '{flag}' not allowed for '{self.tool_name}'")
        return self