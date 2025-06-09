"""Minimal FastAPI server for Website Research Workflow"""

import time
from typing import Any, Dict

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from schema_converter import json_schema_to_pydantic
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


@app.post("/research/test")
async def research_website_test(request: ResearchRequest):
    """Test endpoint that returns mock data in the same format as the real endpoint"""
    start_time = time.time()

    schema_props = request.schema_definition.get("properties", {})

    if request.report_type == "list":
        # Handle list schema (e.g., JobPositions with positions array)
        mock_result = {}
        for prop_name, prop_def in schema_props.items():
            if prop_def.get("type") == "array":
                # Generate mock array data
                item_props = prop_def.get("items", {}).get("properties", {})
                mock_items = []

                # Generate 2-3 mock items
                for i in range(3):
                    mock_item = {}
                    for field_name, field_def in item_props.items():
                        field_type = field_def.get("type", "string")
                        if field_type == "string":
                            mock_item[field_name] = f"Mock {field_name} {i + 1}"
                        elif field_type == "integer":
                            mock_item[field_name] = (i + 1) * 10
                        elif field_type == "array":
                            mock_item[field_name] = [
                                f"Mock item {i + 1}-{j + 1}" for j in range(2)
                            ]
                        else:
                            mock_item[field_name] = f"Mock {field_type} value {i + 1}"
                    mock_items.append(mock_item)

                mock_result[prop_name] = mock_items
            else:
                # Handle non-array properties at top level
                mock_result[prop_name] = f"Mock {prop_name} value"
    else:  # single object
        # Handle single object schema (properties are direct fields)
        mock_result = {}
        for field_name, field_def in schema_props.items():
            field_type = field_def.get("type", "string")
            if field_type == "string":
                mock_result[field_name] = f"Mock {field_name} value"
            elif field_type == "integer":
                mock_result[field_name] = 42
            elif field_type == "array":
                # This is an array field within the single object
                array_items_type = field_def.get("items", {}).get("type", "string")
                if array_items_type == "integer":
                    mock_result[field_name] = [10, 20, 30]
                else:
                    mock_result[field_name] = [
                        f"Mock {field_name} item {i + 1}" for i in range(3)
                    ]
            else:
                mock_result[field_name] = f"Mock {field_type} value"

    # If no properties found, provide a default structure
    if not mock_result:
        if request.report_type == "list":
            mock_result = {
                "items": [
                    {
                        "name": "Mock Item 1",
                        "description": "This is a mock description",
                    },
                    {"name": "Mock Item 2", "description": "Another mock description"},
                ]
            }
        else:
            mock_result = {
                "name": "Mock Item",
                "description": "This is a mock description",
                "value": "Mock Value",
            }

    return ResearchResponse(
        success=True,
        result=mock_result,
        duration_seconds=round(time.time() - start_time, 2),
        report_type=request.report_type,
    )


@app.post("/research")
async def research_website(request: ResearchRequest):
    start_time = time.time()

    try:
        print(f"DEBUG: Received request with report_type: {request.report_type}")
        print(f"DEBUG: Schema definition: {request.schema_definition}")

        target_schema = json_schema_to_pydantic(request.schema_definition)
        print(f"DEBUG: Generated Pydantic schema: {target_schema}")
        print(f"DEBUG: Schema model name: {target_schema.__name__}")
        print(f"DEBUG: Schema JSON schema: {target_schema.model_json_schema()}")

        workflow = WebsiteResearchWorkflow(target_schema=target_schema)
        result = workflow.run_workflow(request.url)

        return ResearchResponse(
            success=True,
            result=result.content.dict(),
            duration_seconds=round(time.time() - start_time, 2),
            report_type=request.report_type,
        )
    except Exception as e:
        print(f"DEBUG: Error occurred: {str(e)}")
        print(f"DEBUG: Error type: {type(e)}")
        import traceback

        print(f"DEBUG: Full traceback: {traceback.format_exc()}")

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
