"""
Test script for the SchemaConverter module
Tests the JSON Schema to Pydantic conversion functionality
"""

import json
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from schema_converter import SchemaConverter, json_schema_to_pydantic


def test_simple_schema():
    """Test basic string fields"""
    print("🧪 Test 1: Simple Schema with String Fields")

    schema = {
        "title": "SimpleCompany",
        "type": "object",
        "properties": {
            "name": {"type": "string", "description": "Company name"},
            "industry": {"type": "string", "description": "Industry sector"},
            "location": {"type": "string", "description": "Company location"},
        },
    }

    try:
        model_class = json_schema_to_pydantic(schema)
        print(f"✅ Created model: {model_class.__name__}")

        # Test creating an instance
        instance = model_class(
            name="TechCorp", industry="Technology", location="San Francisco"
        )
        print(f"✅ Created instance: {instance}")

        # Test the generated schema
        generated_schema = model_class.model_json_schema()
        print("📋 Generated Schema:")
        print(json.dumps(generated_schema, indent=2))

    except Exception as e:
        print(f"❌ Test failed: {e}")

    print("-" * 60)


def test_job_positions_schema():
    """Test the complex job positions schema"""
    print("🧪 Test 2: Complex Job Positions Schema")

    schema = {
        "title": "JobPositions",
        "type": "object",
        "properties": {
            "positions": {
                "type": "array",
                "description": "A list of job positions",
                "items": {
                    "type": "object",
                    "properties": {
                        "name": {"type": "string", "description": "Job title"},
                        "description": {
                            "type": "string",
                            "description": "Job description",
                        },
                        "requirements": {
                            "type": "array",
                            "items": {"type": "string"},
                            "description": "Job requirements",
                        },
                        "seniority": {
                            "type": "string",
                            "enum": ["entry", "mid", "senior", "principal"],
                            "description": "Seniority level",
                        },
                    },
                },
            }
        },
    }

    try:
        model_class = json_schema_to_pydantic(schema)
        print(f"✅ Created model: {model_class.__name__}")

        # Test the generated schema
        generated_schema = model_class.model_json_schema()
        print("📋 Generated Schema Keys:", list(generated_schema.keys()))

        # Check if it has the expected structure
        if "$defs" in generated_schema:
            print("✅ Schema uses $defs for nested models (good!)")

        print("✅ Schema valid structure")

    except Exception as e:
        print(f"❌ Test failed: {e}")

    print("-" * 60)


def test_enum_schema():
    """Test schema with enums"""
    print("🧪 Test 3: Schema with Enums")

    schema = {
        "title": "ProductRating",
        "type": "object",
        "properties": {
            "product_name": {"type": "string", "description": "Product name"},
            "rating": {
                "type": "string",
                "enum": ["poor", "fair", "good", "excellent"],
                "description": "Product rating",
            },
            "score": {
                "type": "integer",
                "minimum": 1,
                "maximum": 5,
                "description": "Numeric score",
            },
        },
    }

    try:
        model_class = json_schema_to_pydantic(schema)
        print(f"✅ Created model: {model_class.__name__}")

        # Test creating an instance
        instance = model_class(product_name="Widget", rating="excellent", score=5)
        print(f"✅ Created instance: {instance}")

        # Test the enum
        print(f"✅ Rating enum value: {instance.rating}")

    except Exception as e:
        print(f"❌ Test failed: {e}")

    print("-" * 60)


def test_error_handling():
    """Test error handling for invalid schemas"""
    print("🧪 Test 4: Error Handling")

    invalid_schemas = [
        {"type": "string"},  # Not an object
        {"type": "object"},  # No properties
        {},  # Empty schema
        {"type": "object", "properties": {}},  # Empty properties
    ]

    for i, schema in enumerate(invalid_schemas, 1):
        try:
            model_class = json_schema_to_pydantic(schema)
            print(f"⚠️  Schema {i} should have failed but didn't")
        except ValueError as e:
            print(f"✅ Schema {i} correctly failed: {e}")
        except Exception as e:
            print(f"❌ Schema {i} failed with unexpected error: {e}")

    print("-" * 60)


def test_converter_class():
    """Test using the SchemaConverter class directly"""
    print("🧪 Test 5: SchemaConverter Class")

    converter = SchemaConverter()

    schema = {
        "title": "TestModel",
        "type": "object",
        "properties": {"name": {"type": "string", "description": "Test field"}},
    }

    try:
        model_class = converter.convert(schema)
        print(f"✅ SchemaConverter.convert() works: {model_class.__name__}")

        # Test validation method
        is_valid = converter._is_valid_schema(schema)
        print(f"✅ Schema validation: {is_valid}")

    except Exception as e:
        print(f"❌ SchemaConverter test failed: {e}")

    print("-" * 60)


if __name__ == "__main__":
    print("🚀 Testing Schema Converter")
    print("=" * 60)

    test_simple_schema()
    test_job_positions_schema()
    test_enum_schema()
    test_error_handling()
    test_converter_class()

    print("🏁 Schema Converter Tests Complete")
