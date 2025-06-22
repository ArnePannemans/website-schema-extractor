from typing import Type

from jsonschema_pydantic import jsonschema_to_pydantic
from pydantic import BaseModel, ConfigDict


# Required for OpenAI compatibility -> Sets additionalProperties to False
class StrictBase(BaseModel):
    model_config = ConfigDict(extra="forbid")


def json_schema_to_prompt(schema: dict) -> str:
    """
    Creates a structured, human-readable prompt directly from a JSON schema.
    """
    prompt = f"SCHEMA: {schema.get('title', 'DataModel')}\n"
    if schema.get("description"):
        prompt += f"PURPOSE: {schema['description']}\n"

    prompt += "FIELDS:\n"

    def format_property(name, prop, indent=0):
        spaces = "  " * indent
        line = f"{spaces}- {name}"

        prop_type = prop.get("type", "unknown")
        if prop_type == "array":
            items = prop.get("items", {})
            item_type = items.get("type", "items")
            if item_type == "object":
                line += " (list of objects)"
            else:
                line += f" (list of {item_type})"
        else:
            line += f" ({prop_type})"

        if prop.get("description"):
            line += f": {prop['description']}"

        return line

    def process_properties(properties, indent=0):
        result = ""
        for prop_name, prop_def in properties.items():
            result += format_property(prop_name, prop_def, indent) + "\n"

            # Handle nested objects in arrays
            if prop_def.get("type") == "array":
                items = prop_def.get("items", {})
                if items.get("type") == "object":
                    nested_props = items.get("properties", {})
                    if nested_props:
                        result += f"{'  ' * (indent + 1)}Each object contains:\n"
                        result += process_properties(nested_props, indent + 2)

            # Handle direct nested objects
            elif prop_def.get("type") == "object":
                nested_props = prop_def.get("properties", {})
                if nested_props:
                    result += f"{'  ' * (indent + 1)}Object contains:\n"
                    result += process_properties(nested_props, indent + 2)

        return result

    properties = schema.get("properties", {})
    prompt += process_properties(properties)

    return prompt.strip()


def json_schema_to_pydantic_model(schema: dict) -> Type[BaseModel]:
    """
    Converts a JSON schema to a Pydantic model using jsonschema-pydantic.
    This library properly handles nested objects in arrays as Pydantic models.
    """
    try:
        pydantic_model = jsonschema_to_pydantic(schema)
        return pydantic_model
    except Exception as e:
        raise ValueError(f"Failed to convert JSON Schema to Pydantic model: {e}") from e
