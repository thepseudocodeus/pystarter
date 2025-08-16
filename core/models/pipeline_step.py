from dataclasses import dataclass
from typing import Optional


@dataclass
class PipelineStep:
    name: str
    cmd: str
    retries: int = 1
    skip_if: Optional[str] = None
