"""Data models for the website schema extractor."""

from typing import Any, Dict

from pydantic import BaseModel, ConfigDict, Field


# Base model with strict validation (required for OpenAI compatibility)
class StrictBase(BaseModel):
    """Base model that sets additionalProperties to False for OpenAI compatibility."""

    model_config = ConfigDict(extra="forbid")


# Content extraction models
class PageContentExtraction(BaseModel):
    """Filtered/condensed content from a single page."""

    url: str
    relevant_content: str | None = Field(
        ...,
        description="Relevant information from the page, or None if nothing relevant",
    )
    extraction_notes: str = Field(
        ...,
        description="Reasoning behind what was filtered and what was thrown away based on the target schema / report",
    )


# API models
class ResearchRequest(BaseModel):
    """Request model for the research API endpoint."""

    url: str
    schema_definition: Dict[str, Any]
    report_type: str = "single"  # "single" or "list"


class ResearchResponse(BaseModel):
    """Response model for the research API endpoint."""

    success: bool
    result: Dict[str, Any]
    duration_seconds: float
    report_type: str = "single"
    error: str = None

