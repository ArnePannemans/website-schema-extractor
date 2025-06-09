from dataclasses import dataclass
from typing import Final


@dataclass(frozen=True)
class WorkflowConfig:
    """Configuration for the workflow."""

    MAX_WORKERS: Final[int] = 6
    MAX_RETRIES: Final[int] = 1
    INITIAL_RETRY_DELAY: Final[float] = 1.0
    MAX_RETRY_DELAY: Final[float] = 60.0


@dataclass(frozen=True)
class ModelConfig:
    """Configuration for LLMs powering the Agents"""

    DISCOVERY_MODEL: Final[str] = "gpt-4.1-mini"
    FILTER_MODEL: Final[str] = "gpt-4.1-mini"
    SYNTHESIS_MODEL: Final[str] = "gpt-4.1"
    SYNTHESIS_MAX_TOKENS: Final[int] = 32768
