"""
Clean, modular JSON Schema to Pydantic converter
"""

import re
from enum import Enum
from typing import Any, Dict, List, Type

from pydantic import BaseModel, Field, create_model


def sanitize_name_for_openai(name: str) -> str:
    """
    Sanitize a name to meet OpenAI's requirements: ^[a-zA-Z0-9_-]+$
    """
    if not name:
        return "DynamicModel"

    # Replace spaces and other characters with underscores
    sanitized = re.sub(r"[^a-zA-Z0-9_-]", "_", name)

    # Ensure it starts with a letter
    if not sanitized[0].isalpha():
        sanitized = f"Model_{sanitized}"

    # Remove consecutive underscores
    sanitized = re.sub(r"_+", "_", sanitized)

    # Remove trailing underscores
    sanitized = sanitized.strip("_")

    print(f"DEBUG: Sanitized name '{name}' -> '{sanitized}'")
    return sanitized


class SchemaConverter:
    """Converts JSON Schema to Pydantic models with clear separation of concerns."""

    # Type mappings in one place
    TYPE_MAPPING = {
        "string": str,
        "integer": int,
        "number": float,
        "boolean": bool,
        "array": list,
        "object": dict,
    }

    def __init__(self):
        self._created_models = {}  # Cache for reused models

    def convert(self, schema_dict: Dict[str, Any]) -> Type[BaseModel]:
        """Main entry point - converts JSON Schema to Pydantic model."""
        print(f"DEBUG: Converting schema: {schema_dict}")

        if not self._is_valid_schema(schema_dict):
            raise ValueError("Invalid JSON Schema provided")

        title = schema_dict.get("title", "DynamicModel")
        sanitized_title = sanitize_name_for_openai(title)

        print(f"DEBUG: Original title: '{title}', sanitized: '{sanitized_title}'")

        return self._process_object(schema_dict, sanitized_title)

    def _is_valid_schema(self, schema: Dict[str, Any]) -> bool:
        """Basic schema validation."""
        return (
            isinstance(schema, dict)
            and schema.get("type") == "object"
            and "properties" in schema
        )

    def _process_object(
        self, obj_schema: Dict[str, Any], model_name: str
    ) -> Type[BaseModel]:
        """Process an object type schema into a Pydantic model."""
        properties = obj_schema.get("properties", {})
        fields = {}

        for field_name, field_def in properties.items():
            python_type = self._get_field_type(field_def, model_name, field_name)
            field_config = self._get_field_config(field_def)
            fields[field_name] = (python_type, field_config)

        return create_model(model_name, **fields)

    def _get_field_type(
        self, field_def: Dict[str, Any], parent_model: str, field_name: str
    ):
        """Determine the Python type for a field definition."""
        field_type = field_def.get("type", "string")

        # Handle enums first
        if field_def.get("enum"):
            enum_name = sanitize_name_for_openai(f"{parent_model}_{field_name}_Enum")
            return self._create_enum(field_def["enum"], enum_name)

        # Handle arrays
        if field_type == "array":
            return self._handle_array_type(field_def, parent_model, field_name)

        # Handle nested objects
        if field_type == "object":
            nested_model_name = sanitize_name_for_openai(f"{parent_model}_{field_name}")
            return self._process_object(field_def, nested_model_name)

        # Handle primitives
        return self.TYPE_MAPPING.get(field_type, str)

    def _handle_array_type(
        self, field_def: Dict[str, Any], parent_model: str, field_name: str
    ):
        """Handle array field types."""
        items_def = field_def.get("items", {})

        if not items_def:
            return List[str]  # Default to list of strings

        items_type = items_def.get("type", "string")

        # Array of objects
        if items_type == "object":
            item_model_name = sanitize_name_for_openai(
                f"{parent_model}_{field_name}_Item"
            )
            item_model = self._process_object(items_def, item_model_name)
            return List[item_model]

        # Array of primitives
        item_python_type = self.TYPE_MAPPING.get(items_type, str)
        return List[item_python_type]

    def _create_enum(self, enum_values: List[Any], enum_name: str) -> Type[Enum]:
        """Create an enum class from values."""
        if not enum_values:
            raise ValueError("Enum must have at least one value")

        # Create clean enum member names
        enum_members = {}
        for value in enum_values:
            # Convert to valid Python identifier
            member_name = str(value).upper().replace("-", "_").replace(" ", "_")
            # Ensure it starts with a letter
            if not member_name[0].isalpha():
                member_name = f"VALUE_{member_name}"
            enum_members[member_name] = value

        return Enum(enum_name, enum_members)

    def _get_field_config(self, field_def: Dict[str, Any]):
        """Get Pydantic field configuration."""
        description = field_def.get("description", "")

        # Add other constraints if needed
        field_kwargs = {}
        if description:
            field_kwargs["description"] = description

        # Handle min/max for numbers
        if field_def.get("minimum") is not None:
            field_kwargs["ge"] = field_def["minimum"]
        if field_def.get("maximum") is not None:
            field_kwargs["le"] = field_def["maximum"]

        return Field(**field_kwargs) if field_kwargs else ...


# Simple function interface for backward compatibility
def json_schema_to_pydantic(schema_dict: Dict[str, Any]) -> Type[BaseModel]:
    """Convert JSON Schema to Pydantic model - clean interface."""
    converter = SchemaConverter()
    return converter.convert(schema_dict)
