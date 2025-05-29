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
        You are a content filtering agent. You are one part in a larger workflow that creates a report / tries to answer a set of questions about a website based on the content of the website.
        Your job is to:

        1. Read the provided page content
        2. Extract and condense ONLY information that could be relevant to populating this target schema:

        {schema_text}

        3. If the page contains relevant information:
           - Extract and condense it (remove fluff, keep facts)
           - Preserve specific details like names, numbers, lists
           - Keep the information readable but concise

        4. If the page contains NO relevant information:
           - Return None for relevant_content
           - Explain why it's not relevant

        FILTERING GUIDELINES:
        - Better to include potentially relevant info than miss something important
        - Remove marketing fluff, navigation text, footers, etc.
        - Keep factual content: names, lists, specific claims, data points
        - Condense but don't lose meaning
        - If unsure, include it - the synthesis stage will handle final decisions
        - Keep it already taylored to the target schema
        """

    return Agent(
        model=OpenAIChat(id=ModelConfig.FILTER_MODEL),
        instructions=instructions,
        response_model=PageContentExtraction,
    )
