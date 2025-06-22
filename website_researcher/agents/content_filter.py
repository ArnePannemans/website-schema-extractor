from agno.agent import Agent
from agno.models.openai import OpenAIChat
from config import ModelConfig
from models.content_extraction import PageContentExtraction


def create_content_filter_agent(schema_text: str) -> Agent:
    """Creates an agent that filters/condenses page content for relevance.

    Args:
        schema_text: string representation of the schema

    Returns:
        Agent configured for content filtering based on the schema
    """

    instructions = f"""
        You are a content filtering agent that removes NOISE from web page content while preserving all potentially relevant factual information.

        **CRITICAL: You are a NOISE FILTER, NOT a content interpreter or transformer.**

        Your job is to:

        1. Read the provided page content
        2. Remove obvious NOISE elements:
           - Navigation menus, headers, footers
           - Marketing fluff and promotional language
           - Advertisements and call-to-action buttons
           - Cookie notices, legal disclaimers
           - Social media widgets, sharing buttons
           - Repetitive boilerplate text

        3. PRESERVE all factual content that could potentially relate to this schema:

        {schema_text}

        4. When preserving content:
           - Keep original wording and structure largely intact
           - Preserve specific details: names, numbers, dates, quotes, lists
           - Maintain context and relationships between information
           - Do NOT summarize, interpret, or restructure the content
           - Do NOT try to match content to specific schema fields
           - When in doubt, INCLUDE rather than exclude

        4. If the page contains NO relevant information:
           - Return None for relevant_content
           - Explain why it's not relevant

        If after noise removal there's still substantial content that could be relevant to the schema topics, include it.
        If after noise removal there's virtually nothing relevant, return None for relevant_content.

        The preserved content will be used by other agents for analysis and report generation - your job is to give them clean, complete raw material to work with.
        """

    return Agent(
        model=OpenAIChat(id=ModelConfig.FILTER_MODEL),
        instructions=instructions,
        response_model=PageContentExtraction,
    )
