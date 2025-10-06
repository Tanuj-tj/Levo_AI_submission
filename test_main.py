import pytest
import json
from unittest.mock import Mock, patch
from fastapi.testclient import TestClient
from datetime import datetime

from main import app
from database import get_db
from schemas import SchemaVersionResponse, VersionListResponse

@pytest.fixture
def client():
    def override_get_db():
        yield Mock()
    
    app.dependency_overrides[get_db] = override_get_db
    
    with TestClient(app) as test_client:
        yield test_client
    
    app.dependency_overrides.clear()

@pytest.fixture
def sample_openapi_json():
    return {
        "openapi": "3.0.0",
        "info": {"title": "Test API", "version": "1.0.0"},
        "paths": {
            "/test": {
                "get": {
                    "responses": {"200": {"description": "Success"}}
                }
            }
        }
    }

@patch('api.schema_controller.SchemaService')
def test_upload_json_schema_app_level(mock_service_class, client, sample_openapi_json):
    mock_service = Mock()
    mock_service_class.return_value = mock_service
    mock_service.upload_schema.return_value = SchemaVersionResponse(
        id=1, application="test-app", service=None, version=1, format="json",
        sha256="abc123", file_path="/path/to/file", created_at=datetime.now()
    )
    
    files = {"spec": ("test.json", json.dumps(sample_openapi_json), "application/json")}
    data = {"application": "test-app"}
    
    response = client.post("/schemas/upload", files=files, data=data)
    assert response.status_code == 200
    
    result = response.json()
    assert result["application"] == "test-app"
    assert result["service"] is None
    assert result["version"] == 1
    assert result["format"] == "json"

@patch('api.schema_controller.SchemaService')
def test_get_latest_schema(mock_service_class, client):
    mock_service = Mock()
    mock_service_class.return_value = mock_service
    mock_service.get_latest_schema.return_value = SchemaVersionResponse(
        id=1, application="test-app", service=None, version=1, format="json",
        sha256="abc123", file_path="/path/to/file", created_at=datetime.now()
    )
    
    response = client.get("/schemas/test-app/latest")
    assert response.status_code == 200
    
    result = response.json()
    assert result["application"] == "test-app"
    assert result["version"] == 1

@patch('api.schema_controller.SchemaService')
def test_get_specific_version(mock_service_class, client):
    mock_service = Mock()
    mock_service_class.return_value = mock_service
    mock_service.get_schema_version.return_value = SchemaVersionResponse(
        id=1, application="test-app", service=None, version=1, format="json",
        sha256="abc123", file_path="/path/to/file", created_at=datetime.now()
    )
    
    response = client.get("/schemas/test-app/versions/1")
    assert response.status_code == 200
    
    result = response.json()
    assert result["version"] == 1

@patch('api.schema_controller.SchemaService')
def test_list_versions(mock_service_class, client):
    mock_service = Mock()
    mock_service_class.return_value = mock_service
    mock_service.list_schema_versions.return_value = VersionListResponse(
        versions=[
            SchemaVersionResponse(
                id=1, application="test-app", service=None, version=1, format="json",
                sha256="abc123", file_path="/path/to/file", created_at=datetime.now()
            )
        ],
        total=1, limit=20, offset=0
    )
    
    response = client.get("/schemas/test-app/versions")
    assert response.status_code == 200
    
    result = response.json()
    assert result["total"] == 1
    assert len(result["versions"]) == 1