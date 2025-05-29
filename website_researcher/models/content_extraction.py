from pydantic import BaseModel, Field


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
