import json
from typing import Any, Dict, List


def schema_to_llm_friendly_format(schema_dict: dict) -> str:
    """
    Convert a JSON Schema into a human-readable, LLM-friendly format.
    """

    def format_property(prop_name: str, prop_info: dict, indent: int = 0) -> str:
        spaces = "  " * indent
        result = f"{spaces}• {prop_name}"

        # Add type information
        prop_type = prop_info.get("type")
        if prop_type == "array":
            items = prop_info.get("items", {})
            if "$ref" in items:
                ref_name = items["$ref"].split("/")[-1]
                result += f" : list of {ref_name}"
            else:
                item_type = items.get("type", "items")
                result += f" : list of {item_type}"
        elif prop_type:
            result += f" : {prop_type}"
        elif "$ref" in prop_info:
            ref_name = prop_info["$ref"].split("/")[-1]
            result += f" ({ref_name})"

        # Add description
        if "description" in prop_info:
            result += f": {prop_info['description']}"

        # Add enum values if present
        if "enum" in prop_info:
            enum_values = ", ".join(prop_info["enum"])
            result += f" [Options: {enum_values}]"

        return result

    def format_object(obj_name: str, obj_info: dict, indent: int = 0) -> str:
        spaces = "  " * indent
        result = f"{spaces}{obj_name}:\n"

        if "description" in obj_info:
            result += f"{spaces}  Description: {obj_info['description']}\n"

        if "properties" in obj_info:
            result += f"{spaces}"
            for prop_name, prop_info in obj_info["properties"].items():
                result += format_property(prop_name, prop_info, indent + 2) + "\n"

        return result

    # Start with main schema
    main_title = schema_dict.get("title", "Data Structure")
    main_desc = schema_dict.get("description", "")

    result = f"{main_title}\n"
    if main_desc:
        result += f"Description: {main_desc}\n"

    # Main properties
    if "properties" in schema_dict:
        for prop_name, prop_info in schema_dict["properties"].items():
            result += format_property(prop_name, prop_info) + "\n"
        result += "\n"

    if "$defs" in schema_dict:
        for def_name, def_info in schema_dict["$defs"].items():
            if def_info.get("type") == "object":
                result += format_object(def_name, def_info) + "\n"

    return result.strip()


def _truncate(text: str, limit: int = 50) -> str:
    text = text.replace("\n", " ")
    return text if len(text) <= limit else text[:limit] + "…"


def parse_iterations(json_str: str) -> List[Dict[str, Any]]:
    data = json.loads(json_str)
    iterations: List[Dict[str, Any]] = []
    pending_calls: Dict[str, Dict[str, Any]] = {}

    for msg in data["messages"]:
        role = msg.get("role")

        # Start a new iteration when the assistant reasons and issues tool calls
        if role == "assistant" and msg.get("tool_calls"):
            iteration = {"reasoning": msg.get("content", "").strip(), "calls": []}
            for tc in msg["tool_calls"]:
                args_raw = tc["function"]["arguments"]
                call = {
                    "id": tc["id"],
                    "name": tc["function"]["name"],
                    "args": _truncate(args_raw),
                }
                iteration["calls"].append(call)
                pending_calls[tc["id"]] = call
            iterations.append(iteration)

        elif role == "tool":
            call_id = msg.get("tool_call_id")
            if call_id in pending_calls:
                result_raw = msg.get("content", "")
                pending_calls[call_id]["result"] = _truncate(result_raw)

    return iterations
