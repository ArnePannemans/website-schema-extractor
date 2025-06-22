import json
import os
from typing import List, Type

from agno.agent import Agent
from agno.models.google import Gemini
from config import ModelConfig
from dotenv import load_dotenv
from models.content_extraction import PageContentExtraction
from pydantic import BaseModel

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")


def create_synthesis_agent(
    pydantic_model: Type[BaseModel], schema_prompt: str
) -> Agent:
    """
    Creates a synthesis agent that combines all page extractions into the final report.

    Args:
        pydantic_model: The Pydantic model that defines the final report structure
        schema_prompt: LLM-friendly version of the schema

    Returns:
        Agent configured for content synthesis
    """

    instructions = f"""
    You are a report generation agent. You are the last agent a workflow that has been tasked with generating a report about a company.
    The previous steps included exploring the company's website and extracting content from multiple web pages.
    Your job is now is to analyze all the extracted content from multiple web pages and synthesize it into a comprehensive, structured report following a fixed structure.

    TARGET SCHEMA TO POPULATE:
    {schema_prompt}

    INPUT FORMAT:
    To populate the schema, you will receive a JSON dump of page extractions, where each extraction contains:
    - url: The source page URL
    - content: The extracted relevant content from that page

    OUTPUT:
    Return a complete instance of the target schema, populated with all available information.
    """

    agent = Agent(
        model=Gemini(
            id=ModelConfig.SYNTHESIS_MODEL,
            api_key=GOOGLE_API_KEY,
        ),
        instructions=instructions,
        response_model=pydantic_model,
        debug_mode=True,
    )

    return agent


def prepare_synthesis_input(page_extractions: List[PageContentExtraction]) -> str:
    """
    Prepare the input text for the synthesis agent by formatting all page extractions.

    Args:
        page_extractions: List of page content extractions

    Returns:
        Formatted text ready for synthesis
    """

    synthesis_data = []

    for extraction in page_extractions:
        extraction_dict = {
            "url": extraction.url,
            "content": extraction.relevant_content,
        }
        synthesis_data.append(extraction_dict)

    # Format as readable JSON
    formatted_input = f"""
        PAGE EXTRACTIONS TO SYNTHESIZE:
        {json.dumps(synthesis_data, indent=2, ensure_ascii=False)}

        SYNTHESIS INSTRUCTIONS:
        Based on the above page extractions, create a comprehensive report that populates the target schema as completely as possible.
    """
    # print words in prompt
    print(f"Words in prompt: {len(formatted_input.split())}")
    return formatted_input
