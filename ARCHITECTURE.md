# Architecture Documentation

## Overview

The OpenAPI Schema Service follows a clean 3-layer architecture pattern that separates concerns and promotes maintainability, testability, and scalability.

## Architecture Layers

### 1. API Layer (`api/`)
- **Purpose**: Handle HTTP requests/responses and route management
- **Components**: FastAPI routers and controllers
- **Responsibilities**:
  - Request validation and parsing
  - Response formatting
  - HTTP status code management
  - Route definitions

### 2. Service Layer (`services/`)
- **Purpose**: Business logic and orchestration
- **Components**: Service classes containing domain logic
- **Responsibilities**:
  - OpenAPI validation
  - File processing and storage
  - Version management
  - Duplicate detection
  - Cross-repository coordination

### 3. Repository Layer (`repositories/`)
- **Purpose**: Data access and persistence
- **Components**: Repository classes for each entity
- **Responsibilities**:
  - Database operations (CRUD)
  - Query optimization
  - Data mapping
  - Transaction management

## Benefits

- **Separation of Concerns**: Each layer has a single responsibility
- **Testability**: Easy to mock dependencies and test in isolation
- **Maintainability**: Changes in one layer don't affect others
- **Scalability**: Can optimize each layer independently
- **Flexibility**: Easy to swap implementations (e.g., database providers)

## Data Flow

```
HTTP Request → API Layer → Service Layer → Repository Layer → Database
                    ↓           ↓              ↓
HTTP Response ← Response ← Business Logic ← Data Access ← Database
```

## Key Design Decisions

1. **Repository Pattern**: Abstracts data access logic
2. **Dependency Injection**: Services receive repositories as dependencies
3. **Pydantic Models**: Type-safe request/response validation
4. **SQLAlchemy ORM**: Database abstraction and relationship management
5. **Async/Await**: Non-blocking I/O operations