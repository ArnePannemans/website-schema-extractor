import sys
from enum import Enum
from pathlib import Path

from agno.agent import Agent, RunResponse
from agno.models.openai import OpenAIChat
from agno.tools.duckduckgo import DuckDuckGoTools
from dotenv import load_dotenv
from pydantic import BaseModel, Field

# Import from parent directory so we can use the tools
sys.path.insert(0, str(Path(__file__).parent.parent))
from tools import get_page_content, list_links_on_page

load_dotenv()


# -------------------------------------------
# Data Models
# -------------------------------------------


class Seniority(Enum):
    """
    Seniority level of a job position.
    """

    ENTRY = "entry"
    MID = "mid"
    SENIOR = "senior"
    PRINCIPAL = "principal"


class JobPosition(BaseModel):
    """
    A single job position.
    """

    name: str = Field(..., description="The name of the job position.")
    description: str = Field(
        ..., description="A short description of the job position."
    )
    requirements: list[str] = (
        Field(..., description="A list of requirements for the job position."),
    )
    seniority: Seniority = (
        Field(..., description="The seniority level of the job position."),
    )


class JobPositions(BaseModel):
    """
    List of job positions at a company.
    """

    positions: list[JobPosition]


# -------------------------------------------
# Agent Definition
# -------------------------------------------


agent = Agent(
    model=OpenAIChat(id="gpt-4.1-mini"),
    tools=[
        list_links_on_page,
        get_page_content,
        DuckDuckGoTools(search=True, news=False),
    ],
    instructions=(
        "Use web search only to find the site to research. "
        "Recursively explore the sitemap with list_links_on_page, fetch content with get_page_content, "
        "Prioritise sitemap exploration before fetching content."
    ),
    show_tool_calls=True,
    response_model=JobPositions,
    debug_mode=True,
)

# -------------------------------------------
# Main
# -------------------------------------------


if __name__ == "__main__":
    response: RunResponse = agent.run(
        "List all the roles at Superlineair. Make sure to include all the roles. "
    )

    job_positions: JobPositions = response.content
