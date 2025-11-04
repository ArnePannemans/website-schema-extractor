import time
from concurrent.futures import ThreadPoolExecutor
from typing import List, Type

from agno.agent import RunResponse
from agno.workflow import Workflow
from pydantic import BaseModel

from .agents.content_filter import create_content_filter_agent
from .agents.report_synthesizer import (
    create_synthesis_agent,
    prepare_synthesis_input,
)
from .agents.url_discovery import create_url_discovery_agent
from .config import ModelConfig, WorkflowConfig
from .models import PageContentExtraction
from .utils import json_schema_to_prompt
from .webscraper_tools import get_page_content


class WebsiteResearchWorkflow(Workflow):
    """
    Automated website research workflow that:
    1. Takes a homepage url and a target schema for the report
    2. Discovers relevant URLs on a company website
    3. Extracts content from discovered pages
    4. Analyzes content for relevance to research questions
    5. Synthesizes findings into a structured report
    """

    description: str = "Automated website research"

    def __init__(self, pydantic_model: Type[BaseModel], **kwargs):
        super().__init__(**kwargs)

        # Configuration objects
        self.workflow_config = WorkflowConfig()
        self.model_config = ModelConfig()

        # Pydantic model and its text representation for prompts
        self.pydantic_model = pydantic_model
        self.schema_prompt = self._generate_schema_prompt(pydantic_model)

        # Workflow agents
        self.url_discovery_agent = create_url_discovery_agent(self.schema_prompt)
        self.content_filter_agent = create_content_filter_agent(self.schema_prompt)
        self.report_synthesis_agent = create_synthesis_agent(
            self.pydantic_model, self.schema_prompt
        )

    def _generate_schema_prompt(self, pydantic_model: Type[BaseModel]) -> str:
        """
        Generate LLM-friendly schema prompt from Pydantic model.

        Args:
            pydantic_model: The Pydantic model to convert

        Returns:
            Human-readable schema prompt for agent instructions
        """
        json_schema = pydantic_model.model_json_schema()
        return json_schema_to_prompt(json_schema)

    def _extract_and_analyze_page_content(
        self, url: str
    ) -> PageContentExtraction | None:
        """
        Extract content from a URL and analyze it for relevance.

        Args:
            url: The URL to process

        Returns:
            PageContentExtraction object if successful, None if all retries failed
        """
        for retry_attempt in range(self.workflow_config.MAX_RETRIES + 1):
            try:
                if retry_attempt > 0:
                    print(
                        f"Retrying URL: {url} (attempt {retry_attempt + 1}/{self.workflow_config.MAX_RETRIES + 1})"
                    )
                else:
                    print(f"Processing URL: {url}")

                raw_page_content = get_page_content(url)

                if not raw_page_content.strip():
                    print(f"No content found for {url}")
                    return None

                content_analysis_prompt = f"""
                URL: {url}
                Page Content:
                {raw_page_content}
                """

                analysis_response: RunResponse = self.content_filter_agent.run(
                    content_analysis_prompt
                )
                extracted_content: PageContentExtraction = analysis_response.content

                return extracted_content

            except Exception as error:
                if retry_attempt < self.workflow_config.MAX_RETRIES:
                    # Exponential backoff delay
                    retry_delay = min(
                        self.workflow_config.INITIAL_RETRY_DELAY * (2**retry_attempt),
                        self.workflow_config.MAX_RETRY_DELAY,
                    )
                    print(f"⚠ Error processing {url}: {error}")
                    print(f"  Retrying in {retry_delay:.1f} seconds...")
                    time.sleep(retry_delay)
                else:
                    print(
                        f"✗ Failed to process {url} after {self.workflow_config.MAX_RETRIES + 1} attempts: {error}"
                    )
                    return None

        return None

    def _discover_relevant_urls(self, homepage_url: str) -> List[str]:
        """
        Phase 1: Discover relevant URLs from the website.

        Args:
            homepage_url: The company's homepage URL to start discovery from

        Returns:
            List of discovered relevant URLs
        """
        print("Phase 1: Discovering relevant URLs...")

        discovery_response: RunResponse = self.url_discovery_agent.run(
            f"Homepage URL: {homepage_url}"
        )
        self.session_state["discovery_response"] = discovery_response.to_json()

        discovered_urls = self.url_discovery_agent.session_state.get(
            "relevant_urls", []
        )
        self.session_state["discovered_urls"] = discovered_urls

        print(f"Discovered {len(discovered_urls)} relevant URLs")

        if not discovered_urls:
            raise ValueError("No relevant URLs found on the website.")

        return discovered_urls

    def _extract_content_from_urls_parallel(
        self, discovered_urls: List[str]
    ) -> List[PageContentExtraction]:
        """
        Phase 2: Process URLs in parallel to extract and filter content.

        Args:
            discovered_urls: List of URLs to process

        Returns:
            List of successful page content extractions
        """
        print("Phase 2: Extracting and analyzing page content")

        successful_extractions = []

        with ThreadPoolExecutor(
            max_workers=self.workflow_config.MAX_WORKERS
        ) as executor:
            url_to_future_mapping = {
                executor.submit(self._extract_and_analyze_page_content, url): url
                for url in discovered_urls
            }

            for future_task in url_to_future_mapping:
                extraction_result = future_task.result()
                if extraction_result is not None:
                    successful_extractions.append(extraction_result)

        print(
            f"Successfully processed {len(successful_extractions)} out of {len(discovered_urls)} URLs"
        )

        self.session_state["successful_extractions"] = [
            extraction.dict() for extraction in successful_extractions
        ]

        return successful_extractions

    def _generate_final_report(
        self, content_extractions: List[PageContentExtraction]
    ) -> RunResponse:
        """
        Phase 3: Synthesize the final report from all page extractions.

        Args:
            content_extractions: List of page content extractions to synthesize

        Returns:
            RunResponse containing the structured report
        """
        print("Phase 3: Synthesizing findings into a structured report...")

        synthesis_input = prepare_synthesis_input(content_extractions)
        return self.report_synthesis_agent.run(synthesis_input)

    def run_workflow(self, homepage_url: str) -> RunResponse:
        """
        Execute the complete website research workflow.

        Args:
            homepage_url: The company's homepage URL to research

        Returns:
            RunResponse containing the structured report
        """
        # Phase 1: Discover relevant URLs
        discovered_urls = self._discover_relevant_urls(homepage_url)

        # Phase 2: Extract and analyze content from URLs
        extracted_content = self._extract_content_from_urls_parallel(
            discovered_urls[: self.workflow_config.MAX_URLS]
        )

        # Phase 3: Generate final structured report
        return self._generate_final_report(extracted_content)
