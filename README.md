# Document Analyzer API

AI-powered document analysis backend built with FastAPI and OpenAI GPT.

## Features

- Upload and analyze documents (PDF, DOCX, TXT)
- AI-powered analysis using OpenAI GPT
- Multi-language support via X-Language header
- RESTful API with OpenAPI (Swagger) documentation
- SQLite database for metadata storage
- Docker containerization

## Project Structure

```
document-analyzer/
├── app/
│   ├── main.py              # FastAPI application
│   ├── models.py            # SQLAlchemy database models
│   ├── database.py          # Database configuration
│   ├── schemas.py           # Pydantic schemas
│   ├── routes/
│   │   └── upload.py        # Upload endpoint
│   ├── services/
│   │   └── openai_service.py # OpenAI integration
│   └── utils/
│       └── file_reader.py   # File parsing utilities
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── .env
```

## Requirements

- Python 3.11+
- Docker (optional)
- OpenAI API key

## Installation & Running

### Option 1: Using Docker (Recommended)

```bash
# Build and run with docker-compose
docker-compose up --build

# The API will be available at http://localhost:8000
```

### Option 2: Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run the application
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Documentation

Once running, access:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Usage

### Upload and Analyze Document

**Endpoint:** `POST /upload`

**Headers:**
- `X-Language`: Language code for response (e.g., "en", "uz")

**Body:**
- `file`: Document file (PDF, DOCX, or TXT)

**Example using curl:**

```bash
curl -X POST "http://localhost:8000/upload" \
  -H "X-Language: en" \
  -F "file=@/path/to/document.pdf"
```

**Example using Python:**

```python
import requests

url = "http://localhost:8000/upload"
headers = {"X-Language": "en"}
files = {"file": open("document.pdf", "rb")}

response = requests.post(url, headers=headers, files=files)
print(response.json())
```

**Response Format:**

```json
{
  "document": {
    "id": 1,
    "file_name": "contract.pdf",
    "upload_timestamp": "2025-01-15T10:30:00"
  },
  "analysis": {
    "summary": "...",
    "parties": ["Party A", "Party B"],
    "key_terms": ["Term 1", "Term 2"],
    "risks": ["Risk 1", "Risk 2"],
    "recommendations": ["Recommendation 1", "Recommendation 2"]
  }
}
```

## Environment Variables

Create a `.env` file with:

```
OPENAI_API_KEY=your_openai_api_key_here
```

## Supported File Types

- PDF (.pdf)
- Microsoft Word (.docx)
- Plain Text (.txt)

## Error Handling

The API handles various error scenarios:
- Invalid file type
- Missing X-Language header
- Empty documents
- OpenAI API failures
- File reading errors

## Development

### Running Tests

```bash
# Install test dependencies
pip install pytest pytest-asyncio httpx

# Run tests
pytest
```

### Database

The application uses SQLite by default. The database file `document_analyzer.db` is created automatically on first run.

## License

MIT
