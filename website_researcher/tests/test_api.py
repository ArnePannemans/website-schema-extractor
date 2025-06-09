"""
Test script for Website Research API - Multiple Examples
"""

import argparse
import json

import requests

JOB_POSITIONS_SCHEMA = {
    "title": "JobPositions",
    "type": "object",
    "properties": {
        "positions": {
            "type": "array",
            "description": "A list of job positions at a company",
            "items": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "The name of the job position",
                    },
                    "description": {
                        "type": "string",
                        "description": "A short description of the job position",
                    },
                    "requirements": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "A list of requirements for the job position",
                    },
                    "seniority": {
                        "type": "string",
                        "enum": ["entry", "mid", "senior", "principal"],
                        "description": "The seniority level of the job position",
                    },
                },
            },
        }
    },
}

AI_AGENT_BLOGS_SCHEMA = {
    "title": "AIAgentBlogPosts",
    "type": "object",
    "properties": {
        "blog_posts": {
            "type": "array",
            "description": "A list of blog posts about AI governance",
            "items": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "The title/name of the blog post",
                    },
                    "brief_summary": {
                        "type": "string",
                        "description": "A brief summary of the blog post content",
                    },
                    "score": {
                        "type": "integer",
                        "description": "Quality/relevance score from 0-5",
                        "minimum": 0,
                        "maximum": 5,
                    },
                    "author": {
                        "type": "string",
                        "description": "The author of the blog post",
                    },
                    "reasoning": {
                        "type": "string",
                        "description": "Reasoning for why this score was given",
                    },
                },
            },
        }
    },
}


def run_research_test(url: str, schema: dict, api_base: str = "http://localhost:8000"):
    payload = {"url": url, "schema_definition": schema}

    try:
        response = requests.post(f"{api_base}/research", json=payload, timeout=300)
        response_data = response.json()
        print(json.dumps(response_data.get("result"), indent=2))
    except Exception as e:
        print(f"💥 Error: {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run website research tests")
    parser.add_argument(
        "--test",
        choices=["jobs", "blogs"],
        default="jobs",
        help="Test to run (jobs=Job Positions, blogs=AI Agent Blog Posts)",
    )
    parser.add_argument(
        "--url",
        default="https://www.ml6.eu/",
        help="URL to analyze (default: https://www.ml6.eu/)",
    )

    args = parser.parse_args()

    if args.test == "jobs":
        print("🧪 TEST: Job Positions")
        print("=" * 50)
        run_research_test(url=args.url, schema=JOB_POSITIONS_SCHEMA)
    else:
        print("🧪 TEST: AI Agent Blog Posts")
        print("=" * 50)
        run_research_test(url=args.url, schema=AI_AGENT_BLOGS_SCHEMA)
