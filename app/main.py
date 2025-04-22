"""Main FastAPI application."""

import json

import uvicorn
from api.api_v0.api import router as api_v0_router
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from mangum import Mangum

app = FastAPI(
    title="URL Crawler API",
    description="API to crawl URLs within a domain",
    version="0.0.1",
    root_path="",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_v0_router, prefix="/api/v0")

standard_handler = Mangum(app)


def handler(event, context):
    """
    Lambda handler for API Gateway events.
    """
    print(f"Received event: {json.dumps(event)}")
    return standard_handler(event, context)


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
