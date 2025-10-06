from sqlalchemy.orm import Session
from sqlalchemy import desc
from models import SchemaVersion
from typing import Optional, List

class SchemaRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_latest(self, application_id: int, service_id: Optional[int] = None) -> Optional[SchemaVersion]:
        return self.db.query(SchemaVersion).filter(
            SchemaVersion.application_id == application_id,
            SchemaVersion.service_id == service_id
        ).order_by(desc(SchemaVersion.version)).first()
    
    def get_by_version(self, application_id: int, version: int, service_id: Optional[int] = None) -> Optional[SchemaVersion]:
        return self.db.query(SchemaVersion).filter(
            SchemaVersion.application_id == application_id,
            SchemaVersion.service_id == service_id,
            SchemaVersion.version == version
        ).first()
    
    def get_max_version(self, application_id: int, service_id: Optional[int] = None) -> Optional[SchemaVersion]:
        return self.db.query(SchemaVersion).filter(
            SchemaVersion.application_id == application_id,
            SchemaVersion.service_id == service_id
        ).order_by(desc(SchemaVersion.version)).first()
    
    def list_versions(self, application_id: int, service_id: Optional[int] = None, 
                     limit: int = 20, offset: int = 0) -> tuple[List[SchemaVersion], int]:
        query = self.db.query(SchemaVersion).filter(
            SchemaVersion.application_id == application_id,
            SchemaVersion.service_id == service_id
        ).order_by(desc(SchemaVersion.version))
        
        total = query.count()
        versions = query.offset(offset).limit(limit).all()
        return versions, total
    
    def create(self, application_id: int, service_id: Optional[int], version: int,
               format_type: str, sha256: str, file_path: str) -> SchemaVersion:
        schema_version = SchemaVersion(
            application_id=application_id,
            service_id=service_id,
            version=version,
            format=format_type,
            sha256=sha256,
            file_path=file_path
        )
        self.db.add(schema_version)
        self.db.flush()
        return schema_version