# Website Schema Extractor

Extracting structured data from websites usually means writing custom scrapers for each site, dealing with changing HTML structures, and manually figuring out which pages contain the information you need. This LLM-powered workflow lets you define what data you want to extract using a Pydantic schema, point it at a website, and it autonomously explores the site, finds relevant pages, and extracts the data into your specified structure.

Some example use cases are finding job listings, product catalogs, company information, pricing tables - if it's on a website and you can describe its structure, the tool can extract it.

## How It Works (with Example)

Say you want to collect all open job positions from a website like https://lovable.dev/. You define a schema:

```python
class JobPosition(BaseModel):
    name: str
    description: str
    requirements: list[str]
    seniority: Seniority  # ENTRY, MID, SENIOR, PRINCIPAL

class JobPositions(BaseModel):
    positions: list[JobPosition]
```

The workflow operates in three phases. **Phase 1: URL Discovery** - starting from the homepage, the first AI agent in the workflow intelligently selects promising URLs based on the target schema and urls, recursively exploring 2-3 levels deep

```
Starting from: https://lovable.dev/
Found: https://lovable.dev/careers
       https://lovable.dev/jobs/senior-engineer
       https://lovable.dev/jobs/product-manager
       https://lovable.dev/team
```

**Phase 2: Content Extraction** - Next, it processes these URLs in parallel, extracting and filtering relevant content from each page. Pages without relevant information are discarded.

```
Processing 4 URLs...

https://lovable.dev/careers
  → General careers page, no specific positions

https://lovable.dev/jobs/senior-engineer
  → Senior Software Engineer
  → Requirements: 5+ years backend, distributed systems experience
  → Remote-friendly, EU timezone

https://lovable.dev/jobs/product-manager
  → Product Manager
  → Requirements: 3+ years PM experience, technical background preferred
  → Hybrid, Amsterdam office

https://lovable.dev/team
  → No job listings, team overview only

Successfully extracted: 2/4 pages
```

**Phase 3: Report Synthesis** - it synthesizes all extracted content into your schema.

```python
JobPositions(
  positions=[
    JobPosition(
      name="Senior Software Engineer",
      description="Build scalable backend systems...",
      requirements=["5+ years backend development", "distributed systems experience"],
      seniority="SENIOR"
    ),
    JobPosition(
      name="Product Manager",
      description="Drive product strategy...",
      requirements=["3+ years PM experience", "technical background preferred"],
      seniority="MID"
    )
  ]
)
```

## Quick Start

### Prerequisites
- Python 3.8+
- Node.js 18+
- OpenAI API key and/or Google AI API key

### Installation

1. Run setup (create venv, install dependencies)
```bash
make setup
```

2. Configure API keys
Edit `website_schema_extractor/.env` and add your API key:
```bash
OPENAI_API_KEY=your_openai_api_key
# AND / OR
GOOGLE_API_KEY=your_google_api_key
```

3. Start the services
```bash
# Terminal 1: Start the API server
make run-api

# Terminal 2: Start the frontend
make run-frontend
```

4. Access the application
- Frontend UI: http://localhost:5173
- API Documentation: http://localhost:8000/docs

## Usage

### Using the Web UI

**1. Add Website URLs**

Enter the websites you want to extract data from:

![Add Websites](media/add_websites.png)

**2. Define Your Schema**

Create fields that describe what data you want to extract:

![Schema Definition](media/schema_definition.png)

**3. View Results**

Get structured data matching your schema:

![Results](media/results.png)

### Using the API
The API accepts POST requests with your schema definition and target URLs. See the API documentation at http://localhost:8000/docs for detailed endpoint information.

### Programmatic Usage
You can also use the workflow directly in Python:

```python
from website_schema_extractor.workflow import WebsiteResearchWorkflow
from pydantic import BaseModel

class YourSchema(BaseModel):
    # Define your schema here
    pass

workflow = WebsiteResearchWorkflow(pydantic_model=YourSchema)
result = workflow.run_workflow("https://example.com")
report = result.content  # Your structured data
```

See `website_schema_extractor/examples/job_positions_example.py` for a complete example.

## Limitations

- Processing time: 30-60 seconds per site depending on complexity
- JavaScript-heavy sites may have incomplete content extraction
