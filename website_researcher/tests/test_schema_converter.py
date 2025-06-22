"""
Test script for the SchemaConverter module
Tests the JSON Schema to Pydantic conversion functionality
"""

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from schema_converter import SchemaConverter, json_to_pydantic


def test_single_item_json():
    json = {
        "title": "CompanyInfo",  # name of the pydantic model
        "type": "object",
        "properties": {
            "name": {"type": "string", "description": "Company name"},
            "industry": {"type": "string", "description": "Industry sector"},
            "location": {"type": "string", "description": "Company location"},
        },
    }

    try:
        CompantInfo = json_to_pydantic(json)
        print(f"Created Pydantic Model: {CompantInfo.__name__}")

        instance = CompantInfo(name="ML6", industry="Technology", location="Ghent")

        assert instance.name == "ML6"
        assert instance.industry == "Technology"
        assert instance.location == "Ghent"

    except Exception:
        raise Exception("❌ Test single item schema failed")


def test_multi_item_json():
    json = {
        "title": "JobPositions",  # name of the pydantic model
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
        JobPositions = json_to_pydantic(json)
        print(f"Created model: {JobPositions.__name__}")

        instance = JobPositions(
            positions=[
                {
                    "name": "Senior Data Scientist",
                    "description": "Lead data science projects and mentor junior team members",
                    "requirements": [
                        "5+ years experience in data science",
                        "Python and SQL proficiency",
                        "Machine learning expertise",
                        "Leadership experience",
                    ],
                    "seniority": "senior",
                },
                {
                    "name": "Frontend Developer",
                    "description": "Build and maintain user-facing web applications",
                    "requirements": [
                        "React/Vue.js experience",
                        "TypeScript knowledge",
                        "CSS and HTML skills",
                        "2+ years experience",
                    ],
                    "seniority": "mid",
                },
                {
                    "name": "Junior DevOps Engineer",
                    "description": "Support infrastructure and deployment processes",
                    "requirements": [
                        "Basic AWS/Azure knowledge",
                        "Docker familiarity",
                        "CI/CD understanding",
                        "Willingness to learn",
                    ],
                    "seniority": "entry",
                },
            ]
        )

        assert len(instance.positions) == 3
        assert instance.positions[0].name == "Senior Data Scientist"
        assert instance.positions[0].seniority.value == "senior"
        assert instance.positions[1].name == "Frontend Developer"
        assert instance.positions[1].seniority.value == "mid"
        assert instance.positions[2].name == "Junior DevOps Engineer"
        assert instance.positions[2].seniority.value == "entry"

    except Exception:
        raise Exception("❌ Test multi item schema failed")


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
            model_class = json_to_pydantic(schema)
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

    test_single_item_json()
    test_multi_item_json()
    test_error_handling()
    # test_converter_class()

    print("🏁 Schema Converter Tests Complete")
