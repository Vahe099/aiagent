from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class RunResult:
    image_path: str
    response: str
    provider: str
    model: str
    success: bool
    error: Optional[str] = None
