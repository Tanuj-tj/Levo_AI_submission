from fastapi import APIRouter, File, UploadFile, Form, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from database import get_db
from services.schema_service import SchemaService
from schemas import SchemaVersionResponse, VersionListResponse

router = APIRouter(prefix="/schemas", tags=["schemas"])

@router.post("/upload", response_model=SchemaVersionResponse)
async def upload_schema(
    application: str = Form(...),
    service: Optional[str] = Form(None),
    spec: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    content = await spec.read()
    schema_service = SchemaService(db)
    return schema_service.upload_schema(application, service, spec.filename, content)

@router.get("/{application}/latest", response_model=SchemaVersionResponse)
def get_latest_schema(
    application: str,
    service: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    schema_service = SchemaService(db)
    return schema_service.get_latest_schema(application, service)

@router.get("/{application}/versions/{version}", response_model=SchemaVersionResponse)
def get_schema_version(
    application: str,
    version: int,
    service: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    schema_service = SchemaService(db)
    return schema_service.get_schema_version(application, version, service)

@router.get("/{application}/versions", response_model=VersionListResponse)
def list_schema_versions(
    application: str,
    service: Optional[str] = Query(None),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db)
):
    schema_service = SchemaService(db)
    return schema_service.list_schema_versions(application, service, limit, offset)