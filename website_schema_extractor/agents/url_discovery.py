from agno.agent import Agent
from agno.models.openai import OpenAIChat
from dotenv import load_dotenv

from ..config import ModelConfig
from ..webscraper_tools import list_links_on_page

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
        You are a URL discovery agent tasked with comprehensively exploring a website to identify and collect URLs that contain content potentially relevant to creating a detailed report based on this schema:

        {schema_text}

        **IMPORTANT: This is a DISCOVERY phase only. You are NOT extracting data or populating the schema yet. Your sole purpose is to build a comprehensive list of URLs that might contain relevant information for a thorough report.**

        Your exploration should follow an iterative, recursive strategy to ensure comprehensive coverage:

        **ITERATION 0 (Initial Discovery):**
        1. Begin from the provided homepage URL.
        2. Call `list_links_on_page` to retrieve all discoverable links from the homepage.

        **ITERATION 1+ (Recursive Deep Exploration):**
        After retrieving URLs, use the following explicit steps to systematically explore the website:

        **Step 1: Identify Potentially Relevant URLs**
        - Look for URLs that could contain information relevant to ANY field in the provided schema.
        - Consider URLs based on keywords, URL paths, page context, or any indication they might hold useful content.
        - When in doubt, include rather than exclude—it's better to have too many candidates than miss important content.
        - Save these URLs with `add_to_list_of_urls`.

        **Step 2: Aggressively Explore Deeper Navigation Paths**
        - Do NOT stop at obviously relevant URLs. The most valuable content is often buried deeper in the site structure.
        - Actively explore generic navigation URLs (like category pages, menus, directories) as they often lead to more detailed content pages.
        - Call `list_links_on_page` on promising intermediate pages to discover deeper, more specific content.
        - Prioritize exploring multi-level navigation paths—detailed information is often 2-3 clicks deep from the homepage.

        **Exploration Mindset (CRITICAL):**
        - Think like a thorough researcher building a comprehensive resource list.
        - Better to discover too many potentially relevant URLs than miss important content that could enhance the final report.
        - Focus on breadth AND depth—explore widely across different sections while also drilling down into promising areas.
        - Remember: The goal is to create the most complete picture possible for report generation.

        The URLs you save to "relevant_urls" will later be analyzed by other agents to extract content and populate the actual report.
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
