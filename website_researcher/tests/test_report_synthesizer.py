"""
Simple mock test for the report synthesizer agent to test Gemini connection.
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from agents.report_synthesizer import create_synthesis_agent, prepare_synthesis_input
from models.content_extraction import PageContentExtraction
from pydantic import BaseModel, Field


# Simple test schema
class CompanyInfo(BaseModel):
    """Basic company information for testing."""

    name: str = Field(description="Company name")
    industry: str = Field(description="Industry sector")
    description: str = Field(description="Company description")
    employees: int | None = Field(default=None, description="Number of employees")


def test_report_synthesizer():
    """Test the report synthesizer agent with mock data."""

    # Create mock page extractions
    mock_extractions = [
        PageContentExtraction(
            url="https://example.com/about",
            relevant_content="TechCorp is a leading artificial intelligence company founded in 2020. We specialize in machine learning solutions for enterprise clients.",
            extraction_notes="Found company name, industry, and founding information on about page",
        ),
        PageContentExtraction(
            url="https://example.com/team",
            relevant_content="Our team consists of 150+ engineers, data scientists, and business professionals working across three offices.",
            extraction_notes="Found employee count information on team page",
        ),
        PageContentExtraction(
            url="https://example.com/services",
            relevant_content="We provide AI consulting, custom ML model development, and data analytics services to Fortune 500 companies.",
            extraction_notes="Found service offerings and target market information",
        ),
    ]

    # Create schema prompt
    schema_prompt = """
    SCHEMA: CompanyInfo
    PURPOSE: Basic company information for testing
    FIELDS:
    - name (string): Company name
    - industry (string): Industry sector
    - description (string): Company description
    - employees (number): Number of employees
    """

    print("Creating synthesis agent...")
    synthesis_agent = create_synthesis_agent(CompanyInfo, schema_prompt)

    print("Preparing synthesis input...")
    synthesis_input = prepare_synthesis_input(mock_extractions)
    print(f"Input prepared: {len(synthesis_input)} characters")

    print("Running synthesis agent...")
    try:
        response = synthesis_agent.run(synthesis_input)
        print("✅ Synthesis successful!")
        print(f"Response type: {type(response.content)}")
        print(f"Generated report: {response.content}")

        # Validate the response is a proper CompanyInfo instance
        if isinstance(response.content, CompanyInfo):
            print("✅ Response is valid CompanyInfo instance")
            print(f"Company name: {response.content.name}")
            print(f"Industry: {response.content.industry}")
            print(f"Description: {response.content.description}")
            print(f"Employees: {response.content.employees}")
        else:
            print(f"❌ Response is not CompanyInfo instance: {type(response.content)}")

    except Exception as e:
        print(f"❌ Synthesis failed: {e}")
        raise


if __name__ == "__main__":
    test_report_synthesizer()
