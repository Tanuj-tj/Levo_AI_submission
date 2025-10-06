from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List

class SchemaVersionResponse(BaseModel):
    id: int
    application: str
    service: Optional[str]
    version: int
    format: str
    sha256: str
    file_path: str
    created_at: datetime
    
    model_config = {"from_attributes": True}

class VersionListResponse(BaseModel):
    versions: List[SchemaVersionResponse]
    total: int
    limit: int
    offset: int