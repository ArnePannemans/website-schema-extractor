"""Minimal FastAPI server for Website Research Workflow"""

import time
from enum import Enum
from typing import Any, Dict, Type

from fastapi import FastAPI
from pydantic import BaseModel, Field, create_model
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


def json_schema_to_pydantic(schema_dict: Dict[str, Any]) -> Type[BaseModel]:
    """
    Convert JSON Schema to Pydantic model.
    Handles nested objects, arrays, and enums properly.
    """

    def create_enum(enum_values: list, name: str = "DynamicEnum"):
        return Enum(name, {str(v).upper().replace("-", "_"): v for v in enum_values})

    def process_object_schema(obj_schema: dict, model_name: str = "DynamicModel"):
        properties = obj_schema.get("properties", {})
        fields = {}

        for field_name, field_def in properties.items():
            field_type = field_def.get("type", "string")
            description = field_def.get("description", "")

            if field_def.get("enum"):
                # Handle enums
                enum_class = create_enum(
                    field_def["enum"], f"{model_name}{field_name.title()}Enum"
                )
                python_type = enum_class
            elif field_type == "array":
                # Handle arrays
                items = field_def.get("items", {})
                if items.get("type") == "object":
                    # Array of objects
                    item_model = process_object_schema(
                        items, f"{model_name}{field_name.title()}Item"
                    )
                    python_type = list[item_model]
                else:
                    # Array of primitives
                    item_type = {
                        "string": str,
                        "integer": int,
                        "number": float,
                        "boolean": bool,
                    }.get(items.get("type", "string"), str)
                    python_type = list[item_type]
            elif field_type == "object":
                # Nested object
                nested_model = process_object_schema(
                    field_def, f"{model_name}{field_name.title()}"
                )
                python_type = nested_model
            else:
                # Primitive types
                python_type = {
                    "string": str,
                    "integer": int,
                    "number": float,
                    "boolean": bool,
                }.get(field_type, str)

            # Create field with description
            if description:
                fields[field_name] = (python_type, Field(..., description=description))
            else:
                fields[field_name] = (python_type, ...)

        return create_model(model_name, **fields)

    title = schema_dict.get("title", "DynamicModel")
    return process_object_schema(schema_dict, title)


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
