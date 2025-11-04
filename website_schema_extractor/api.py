"""Minimal FastAPI server for Website Research Workflow"""

import time

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .models import ResearchRequest, ResearchResponse
from .utils import json_schema_to_pydantic_model
from .workflow import WebsiteResearchWorkflow

app = FastAPI(title="Website Research API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/research")
async def research_website(request: ResearchRequest):
    start_time = time.time()

    try:
        json_schema = request.schema_definition
        pydantic_model = json_schema_to_pydantic_model(json_schema)

        workflow = WebsiteResearchWorkflow(pydantic_model=pydantic_model)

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
