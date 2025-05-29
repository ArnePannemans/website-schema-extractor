from agno.agent import Agent
from agno.models.openai import OpenAIChat
from config import ModelConfig
from dotenv import load_dotenv
from tools import list_links_on_page

load_dotenv()


def add_to_list_of_urls(agent: Agent, url: list[str]):
    """
    Add newly discovered urls to the list of relevant urls if they may contain information relevant to the report.
    """
    agent.session_state["relevant_urls"].extend(url)


def create_url_discovery_agent(schema_text: str) -> Agent:
    """
    Creates a URL discovery agent that explores a website to find URLs relevant
    to populating the given Pydantic schema.

    Args:
        schema_text: string representation of the schema

    Returns:
        Agent configured for URL discovery based on the schema
    """

    instructions = f"""
        You are a URL discovery agent tasked with deeply exploring a website to find URLs relevant to populating the provided schema:

        {schema_text}

        Your exploration should follow an iterative, recursive strategy:

        **ITERATION 0 (Initial Discovery):**
        1. Begin from the provided homepage URL.
        2. Call `list_links_on_page` to retrieve all discoverable links from the homepage.

        **ITERATION 1+ (Recursive Deep Exploration):**
        After retrieving URLs, use the following explicit steps to reason about and explore URLs further:

        **Step 1: Save Potentially Relevant URLs**
        - Identify URLs clearly related to the schema fields based on keywords, URL paths, or page context.
        - Save these URLs with `add_to_list_of_urls`.

        **Step 2: Aggressively Explore Promising Generic URLs**
        - Do NOT stop at clearly relevant URLs if deeper pages may contain even more detailed or richer content.
        - If a URL appears generic or seems like it could link to more detailed pages, explicitly and aggressively call `list_links_on_page` on these URLs.
        - Deeply nested pages often hold the richest and most detailed schema-specific content. Prioritize detailed, granular pages over broad overview pages.

        **Exploration Mindset (CRITICAL):**
        - Adopt a thorough, curious mindset. Better to explore deeper levels and discard irrelevant links afterward than miss detailed, nested relevant content.
        - When in doubt, explore deeper.
        - Your primary driver must be the schema—evaluate all links based on their potential to populate detailed schema fields comprehensively.

        The URLs you save to "relevant_urls" will subsequently have their contents fetched and analyzed to populate the schema directly.
    """

    agent = Agent(
        model=OpenAIChat(id=ModelConfig.DISCOVERY_MODEL),
        tools=[
            list_links_on_page,
            add_to_list_of_urls,
        ],
        instructions=instructions,
        session_state={"relevant_urls": []},
        add_state_in_messages=True,
        show_tool_calls=True,
        debug_mode=True,
    )

    return agent
