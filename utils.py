import hashlib
import json
import yaml
from pathlib import Path
from typing import Tuple, Dict, Any
from openapi_spec_validator import validate_spec
from openapi_spec_validator.exceptions import OpenAPISpecValidatorError as OpenAPIValidationError

def compute_sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()

def detect_format_and_parse(content: bytes, filename: str) -> Tuple[str, Dict[Any, Any]]:
    """Detect format and parse OpenAPI spec"""
    # Try to determine format from extension first
    if filename.lower().endswith('.json'):
        format_type = 'json'
        try:
            spec = json.loads(content.decode('utf-8'))
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON format: {e}")
    elif filename.lower().endswith(('.yaml', '.yml')):
        format_type = 'yaml'
        try:
            spec = yaml.safe_load(content.decode('utf-8'))
        except yaml.YAMLError as e:
            raise ValueError(f"Invalid YAML format: {e}")
    else:
        # Try to parse as JSON first, then YAML
        try:
            spec = json.loads(content.decode('utf-8'))
            format_type = 'json'
        except json.JSONDecodeError:
            try:
                spec = yaml.safe_load(content.decode('utf-8'))
                format_type = 'yaml'
            except yaml.YAMLError:
                raise ValueError("File must be valid JSON or YAML")
    
    return format_type, spec

def validate_openapi_spec(spec: Dict[Any, Any]) -> None:
    """Validate OpenAPI 3.x specification"""
    try:
        validate_spec(spec)
    except OpenAPIValidationError as e:
        raise ValueError(f"Invalid OpenAPI specification: {e}")

def get_file_path(application: str, service: str = None, version: int = 1, format_type: str = 'json') -> Path:
    """Generate file path for schema storage"""
    import config
    SCHEMAS_ROOT = config.SCHEMAS_ROOT
    
    if service:
        return SCHEMAS_ROOT / application / service / f"v{version}.{format_type}"
    else:
        return SCHEMAS_ROOT / application / "_app" / f"v{version}.{format_type}"

def save_schema_file(file_path: Path, content: bytes) -> None:
    """Save schema content to filesystem"""
    file_path.parent.mkdir(parents=True, exist_ok=True)
    with open(file_path, 'wb') as f:
        f.write(content)