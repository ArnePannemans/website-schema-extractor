from agno.agent import Agent, RunResponse
from agno.models.openai import OpenAIChat
from config import ModelConfig
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from tools import list_links_on_page
from utils import parse_iterations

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
        You are a URL discovery agent tasked with exploring a website to find pages that contain information that can help the next AI agent fill in the fields of the following report about the company:

        {schema_text}

        Your job follows an iterative exploration process:

        **ITERATION 0 (Initial Discovery):**
        1. Start with the homepage URL provided
        2. Use list_links_on_page to retrieve all discoverable links on the Homepage URL

        **ITERATION 1+ (Analysis and Deeper Exploration):**
        After getting the output from tools, you need to perform a two-step reasoning process:

        **Step 1 - Save Relevant URLs:**
        - Analyze each discovered link to determine if it's relevant to the report
        - Consider URL Path and Keywords: look for terms in the URL that appear relevant for filling in the fields of the report
        - Use add_to_list_of_urls to save URLs that likely contain the actual content needed for the report (these will be used by the next agent for content extraction)

        **Step 2 - Explore Generic URLs Deeper:**
        - Identify URLs from the previous output that are promising to explore deeper (e.g. they are generic)
        - Call list_links_on_page on these generic URLs to explore them deeper, as more detailed/specific pages often contain better content for answering the questions
        - Repeat this process: analyze the newly discovered links and decide which to save vs. explore further

        **EXPLORATION STRATEGY:**
        * **Schema-Driven:** Your primary driver for judging a URL's promise is its potential to contribute data to the DETAILED SCHEMA. The descriptions within the schema are critical.
        * **Iterative Depth:** Don't just collect surface-level links - explore promising generic paths to find the specific pages with actual content
        * **Two-Phase Thinking:** Always distinguish between "URLs with content to extract" vs "URLs that need deeper exploration"

        Remember: You're building a list of URLs that the next agent will analyze to extract the actual data with the goal of populating the target schema. More specific pages generally yield better content than generic navigation pages. Don't be lazy, better to explore too much than to miss some.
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


if __name__ == "__main__":

    class ClientDiscovery(BaseModel):
        """
        Client discovery report.
        """

        client_names: list[str] = Field(
            ...,
            description="I want to know ALL the names of the clients that the company has worked with.",
        )

    homepage_url = "https://www.ml6.eu/"

    agent = create_url_discovery_agent(ClientDiscovery)

    prompt = f"""
        Homepage URL: {homepage_url}.
    """

    response: RunResponse = agent.run(prompt)

    json_response = response.to_json()
    iterations = parse_iterations(json_response)

    # Print agent iterations
    for i, it in enumerate(iterations, 1):
        print(f"\n--- Iteration {i} ---")
        print("Reasoning:")
        print(it["reasoning"])
        print("Calls:")
        for c in it["calls"]:
            print(f"  • {c['name']}({c['args']}) → {c.get('result')}")

    # Print selected URLs
    print("\n\n Relevant URLs:")
    print(agent.session_state.get("relevant_urls", []))
