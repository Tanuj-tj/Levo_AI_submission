from sqlalchemy.orm import Session
from fastapi import HTTPException
from typing import Optional, List
from repositories.application_repository import ApplicationRepository
from repositories.service_repository import ServiceRepository
from repositories.schema_repository import SchemaRepository
from utils import compute_sha256, detect_format_and_parse, validate_openapi_spec, get_file_path, save_schema_file
from config import ALLOW_DUPLICATE_CONTENT
from schemas import SchemaVersionResponse, VersionListResponse

class SchemaService:
    def __init__(self, db: Session):
        self.db = db
        self.app_repo = ApplicationRepository(db)
        self.service_repo = ServiceRepository(db)
        self.schema_repo = SchemaRepository(db)
    
    def upload_schema(self, application: str, service: Optional[str], 
                     filename: str, content: bytes) -> SchemaVersionResponse:
        # Validate file extension
        if not filename.lower().endswith(('.json', '.yaml', '.yml')):
            raise HTTPException(status_code=400, detail="File must be .json, .yaml, or .yml")
        
        # Validate content
        sha256_hash = compute_sha256(content)
        try:
            format_type, parsed_spec = detect_format_and_parse(content, filename)
            validate_openapi_spec(parsed_spec)
        except ValueError as e:
            raise HTTPException(status_code=422, detail=str(e))
        
        # Get or create application
        app_obj = self.app_repo.get_by_name(application)
        if not app_obj:
            app_obj = self.app_repo.create(application)
        
        # Get or create service if provided
        service_obj = None
        if service:
            service_obj = self.service_repo.get_by_name_and_app(service, app_obj.id)
            if not service_obj:
                service_obj = self.service_repo.create(service, app_obj.id)
        
        # Check for duplicate content
        if not ALLOW_DUPLICATE_CONTENT:
            latest_version = self.schema_repo.get_latest(
                app_obj.id, service_obj.id if service_obj else None
            )
            if latest_version and latest_version.sha256 == sha256_hash:
                raise HTTPException(status_code=409, detail="Duplicate content not allowed")
        
        # Get next version number
        max_version = self.schema_repo.get_max_version(
            app_obj.id, service_obj.id if service_obj else None
        )
        next_version = (max_version.version + 1) if max_version else 1
        
        # Generate file path and save
        file_path = get_file_path(application, service, next_version, format_type)
        save_schema_file(file_path, content)
        
        # Create schema version record
        schema_version = self.schema_repo.create(
            app_obj.id,
            service_obj.id if service_obj else None,
            next_version,
            format_type,
            sha256_hash,
            str(file_path)
        )
        
        self.db.commit()
        
        return SchemaVersionResponse(
            id=schema_version.id,
            application=application,
            service=service,
            version=next_version,
            format=format_type,
            sha256=sha256_hash,
            file_path=str(file_path),
            created_at=schema_version.created_at
        )
    
    def get_latest_schema(self, application: str, service: Optional[str] = None) -> SchemaVersionResponse:
        app_obj = self.app_repo.get_by_name(application)
        if not app_obj:
            raise HTTPException(status_code=404, detail="Application not found")
        
        service_id = None
        if service:
            service_obj = self.service_repo.get_by_name_and_app(service, app_obj.id)
            if not service_obj:
                raise HTTPException(status_code=404, detail="Service not found")
            service_id = service_obj.id
        
        schema_version = self.schema_repo.get_latest(app_obj.id, service_id)
        if not schema_version:
            raise HTTPException(status_code=404, detail="No schema versions found")
        
        return SchemaVersionResponse(
            id=schema_version.id,
            application=application,
            service=service,
            version=schema_version.version,
            format=schema_version.format,
            sha256=schema_version.sha256,
            file_path=schema_version.file_path,
            created_at=schema_version.created_at
        )
    
    def get_schema_version(self, application: str, version: int, 
                          service: Optional[str] = None) -> SchemaVersionResponse:
        app_obj = self.app_repo.get_by_name(application)
        if not app_obj:
            raise HTTPException(status_code=404, detail="Application not found")
        
        service_id = None
        if service:
            service_obj = self.service_repo.get_by_name_and_app(service, app_obj.id)
            if not service_obj:
                raise HTTPException(status_code=404, detail="Service not found")
            service_id = service_obj.id
        
        schema_version = self.schema_repo.get_by_version(app_obj.id, version, service_id)
        if not schema_version:
            raise HTTPException(status_code=404, detail="Schema version not found")
        
        return SchemaVersionResponse(
            id=schema_version.id,
            application=application,
            service=service,
            version=schema_version.version,
            format=schema_version.format,
            sha256=schema_version.sha256,
            file_path=schema_version.file_path,
            created_at=schema_version.created_at
        )
    
    def list_schema_versions(self, application: str, service: Optional[str] = None,
                           limit: int = 20, offset: int = 0) -> VersionListResponse:
        app_obj = self.app_repo.get_by_name(application)
        if not app_obj:
            raise HTTPException(status_code=404, detail="Application not found")
        
        service_id = None
        if service:
            service_obj = self.service_repo.get_by_name_and_app(service, app_obj.id)
            if not service_obj:
                raise HTTPException(status_code=404, detail="Service not found")
            service_id = service_obj.id
        
        versions, total = self.schema_repo.list_versions(app_obj.id, service_id, limit, offset)
        
        return VersionListResponse(
            versions=[
                SchemaVersionResponse(
                    id=v.id,
                    application=application,
                    service=service,
                    version=v.version,
                    format=v.format,
                    sha256=v.sha256,
                    file_path=v.file_path,
                    created_at=v.created_at
                ) for v in versions
            ],
            total=total,
            limit=limit,
            offset=offset
        )