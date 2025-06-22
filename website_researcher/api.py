"""Minimal FastAPI server for Website Research Workflow"""

import time
from typing import Any, Dict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from utils import json_schema_to_prompt, json_schema_to_pydantic_model
from workflow import WebsiteResearchWorkflow

app = FastAPI(title="Website Research API", version="0.1.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ResearchRequest(BaseModel):
    url: str
    schema_definition: Dict[str, Any]
    report_type: str = "single"  # "single" or "list"


class ResearchResponse(BaseModel):
    success: bool
    result: Dict[str, Any]
    duration_seconds: float
    report_type: str = "single"  # Pass through the report type
    error: str = None


@app.post("/research")
async def research_website(request: ResearchRequest):
    start_time = time.time()

    try:
        json_schema = request.schema_definition
        pydantic_model = json_schema_to_pydantic_model(json_schema)
        schema_prompt = json_schema_to_prompt(json_schema)

        workflow = WebsiteResearchWorkflow(
            pydantic_model=pydantic_model, schema_prompt=schema_prompt
        )

        result = workflow.run_workflow(request.url)

        return ResearchResponse(
            success=True,
            result=result.content.dict(),
            duration_seconds=round(time.time() - start_time, 2),
            report_type=request.report_type,
        )

    except Exception as e:
        return ResearchResponse(
            success=False,
            result={},
            duration_seconds=round(time.time() - start_time, 2),
            report_type=request.report_type,
            error=str(e),
        )


@app.get("/")
async def root():
    return {"message": "Website Research API"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
