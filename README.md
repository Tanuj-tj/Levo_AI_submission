# OpenAPI Schema Service

A FastAPI-based backend service for uploading, validating, storing, versioning, and retrieving OpenAPI schemas with SQLite persistence and filesystem storage.

## Features

- **Upload & Validate**: Accept OpenAPI 3.x specs in JSON/YAML format with validation
- **Versioning**: Auto-increment versioning per application/service scope
- **Storage**: Persist files on filesystem with metadata in SQLite
- **Deduplication**: Configurable duplicate content detection via SHA256
- **Retrieval**: Get latest or specific versions with metadata
- **Pagination**: List versions with limit/offset support
- **CLI Compatible**: Designed for integration with `levo` CLI tool

## Quick Start

### Installation

```bash
pip install -r requirements.txt
```

### Run the Service

```bash
python main.py
```

The service will start on `http://localhost:8000`. Visit `http://localhost:8000/docs` for interactive API documentation.

### Configuration

Environment variables:

- `DATABASE_URL`: SQLite database path (default: `sqlite:///./schemas.db`)
- `SCHEMAS_ROOT`: File storage root directory (default: `./data/schemas`)
- `ALLOW_DUPLICATE_CONTENT`: Allow duplicate content uploads (default: `false`)

## API Endpoints

### Upload Schema

**POST** `/schemas/upload`

Upload and validate an OpenAPI schema.

**Form Data:**
- `application` (string, required): Application name
- `service` (string, optional): Service name
- `spec` (file, required): OpenAPI spec file (.json, .yaml, .yml)

**Response:** Schema metadata with version information

**Example:**
```bash
curl -X POST "http://localhost:8000/schemas/upload" \
  -F "application=my-app" \
  -F "service=user-service" \
  -F "spec=@openapi.yaml"
```

### Get Latest Schema

**GET** `/schemas/{application}/latest`

Get metadata for the latest schema version.

**Query Parameters:**
- `service` (optional): Service name

**Example:**
```bash
curl "http://localhost:8000/schemas/my-app/latest?service=user-service"
```

### Get Specific Version

**GET** `/schemas/{application}/versions/{version}`

Get metadata for a specific schema version.

**Query Parameters:**
- `service` (optional): Service name

### List Versions

**GET** `/schemas/{application}/versions`

List all schema versions with pagination.

**Query Parameters:**
- `service` (optional): Service name
- `limit` (optional): Results per page (default: 20, max: 100)
- `offset` (optional): Results offset (default: 0)



## Storage Structure

Files are stored in the following pattern:

```
data/schemas/
├── {application}/
│   ├── _app/                    # Application-level schemas
│   │   ├── v1.json
│   │   └── v2.yaml
│   └── {service}/               # Service-level schemas
│       ├── v1.json
│       └── v2.yaml
```

## Database Schema

### Applications
- `id`: Primary key
- `name`: Unique application name
- `created_at`: Creation timestamp

### Services
- `id`: Primary key
- `name`: Service name (unique per application)
- `application_id`: Foreign key to applications
- `created_at`: Creation timestamp

### Schema Versions
- `id`: Primary key
- `application_id`: Foreign key to applications
- `service_id`: Foreign key to services (nullable)
- `version`: Version number (auto-increment per app/service)
- `format`: File format ('json' or 'yaml')
- `sha256`: Content hash for deduplication
- `file_path`: Filesystem path to the spec file
- `created_at`: Creation timestamp

## Versioning Rules

- **Application Level**: When `service` is omitted, versions increment per application
- **Service Level**: When `service` is provided, versions increment per application+service combination
- **Uniqueness**: `(application_id, service_id, version)` must be unique
- **Auto-increment**: Versions start at 1 and increment automatically

## CLI Integration

The service is designed to work with the `levo` CLI:

### Import Schema
```bash
levo import --spec /path/to/openapi.yaml --application my-app --service user-service
```
This calls `POST /schemas/upload`

### Test with Latest Schema
```bash
levo test --application my-app --service user-service
```
This calls `GET /schemas/my-app/latest?service=user-service` to get schema metadata

## Error Handling

- **400**: Missing required fields, unsupported file type
- **404**: Application/Service/Version not found
- **409**: Duplicate content when duplicates not allowed
- **422**: Invalid OpenAPI specification
- **500**: Unexpected server errors

## Testing

Run the test suite:

```bash
pytest tests/ -v
```

Tests use mocking to avoid database dependencies and cover:
- Schema upload and validation
- Versioning logic
- Duplicate content handling
- All retrieval endpoints
- Error conditions
- Pagination

## Development

### Project Structure

The service follows a clean 3-layer architecture:

```
├── main.py                      # FastAPI application entry point
├── api/
│   └── schema_controller.py     # API layer - FastAPI routes
├── services/
│   └── schema_service.py        # Business logic layer
├── repositories/
│   ├── application_repository.py
│   ├── service_repository.py
│   └── schema_repository.py     # Data access layer
├── models.py                    # SQLAlchemy models
├── database.py                  # Database configuration
├── schemas.py                   # Pydantic response models
├── utils.py                     # Utility functions
├── config.py                    # Configuration settings
├── tests/
│   └── test_main.py             # Unit tests with mocking
├── requirements.txt             # Dependencies
├── ARCHITECTURE.md              # Architecture documentation
└── README.md                   # This file
```

### Architecture Layers

- **API Layer** (`api/`): FastAPI routes and request/response handling
- **Service Layer** (`services/`): Business logic, validation, and orchestration
- **Repository Layer** (`repositories/`): Data access and database operations

### Adding Authentication

The service is structured to easily add authentication. Create a dependency function and add it to protected endpoints:

```python
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer

security = HTTPBearer()

async def verify_token(token: str = Depends(security)):
    # Add your token verification logic here
    if not verify_jwt_token(token.credentials):
        raise HTTPException(status_code=401, detail="Invalid token")
    return token

# Add to endpoints
@app.post("/schemas/upload", dependencies=[Depends(verify_token)])
async def upload_schema(...):
    # endpoint logic
```

## License

MIT License