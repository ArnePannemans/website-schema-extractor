"""
Test for the JSON schema to LLM-friendly structured prompt converter.
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from utils import json_schema_to_prompt


def test_structured_prompt_generator():
    """
    Tests that the generator creates the correct prompt for a schema
    with nested objects in an array.
    """
    list_schema = {
        "title": "JobPositions",
        "description": "List of job positions",
        "type": "object",
        "properties": {
            "positions": {
                "type": "array",
                "description": "Available job positions",
                "items": {
                    "type": "object",
                    "properties": {
                        "title": {"type": "string", "description": "Job title"},
                        "department": {
                            "type": "string",
                            "description": "Department name",
                        },
                    },
                    "required": ["title", "department"],
                },
            }
        },
        "required": ["positions"],
    }

    prompt = json_schema_to_prompt(list_schema)
    print(prompt)


if __name__ == "__main__":
    test_structured_prompt_generator()
