"""Minimal FastAPI server for Website Research Workflow"""

import time
from typing import Any, Dict

from fastapi import FastAPI
from pydantic import BaseModel
from schema_converter import json_schema_to_pydantic
from workflow import WebsiteResearchWorkflow

app = FastAPI(title="Website Research API", version="0.1.0")


class ResearchRequest(BaseModel):
    url: str
    schema_definition: Dict[str, Any]


class ResearchResponse(BaseModel):
    success: bool
    result: Dict[str, Any]
    duration_seconds: float
    error: str = None


@app.post("/research")
async def research_website(request: ResearchRequest):
    start_time = time.time()

    try:
        target_schema = json_schema_to_pydantic(request.schema_definition)
        workflow = WebsiteResearchWorkflow(target_schema=target_schema)
        result = workflow.run_workflow(request.url)

        return ResearchResponse(
            success=True,
            result=result.content.dict(),
            duration_seconds=round(time.time() - start_time, 2),
        )
    except Exception as e:
        return ResearchResponse(
            success=False,
            result={},
            duration_seconds=round(time.time() - start_time, 2),
            error=str(e),
        )


@app.get("/")
async def root():
    return {"message": "Website Research API"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
