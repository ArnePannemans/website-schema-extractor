"""Example usage of the website research workflow for job positions."""

import sys
from enum import Enum
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from pydantic import BaseModel, Field
from rich import print
from workflow import WebsiteResearchWorkflow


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
    requirements: list[str] = Field(
        ..., description="A list of requirements for the job position."
    )
    seniority: Seniority = Field(
        ..., description="The seniority level of the job position."
    )


class JobPositions(BaseModel):
    """
    List of job positions at a company.
    """

    positions: list[JobPosition] = Field(
        ..., description="A list of job positions at a company."
    )


def main():
    """Run the job positions research workflow."""
    workflow = WebsiteResearchWorkflow(
        pydantic_model=JobPositions, session_id="website-research-job-positions"
    )

    result = workflow.run_workflow("https://www.ml6.eu/")
    report: JobPositions = result.content

    print(report)


if __name__ == "__main__":
    main()
