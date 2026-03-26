from dataclasses import dataclass, field
from typing import List


@dataclass(frozen=True)
class AgentConfig:
    agent_name: str
    system_prompt: str
    max_tokens: int = 1024
    temperature: float = 0.7
    prompts: List[str] = field(default_factory=list)
