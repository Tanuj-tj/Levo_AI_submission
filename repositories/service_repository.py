from sqlalchemy.orm import Session
from models import Service
from typing import Optional

class ServiceRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_name_and_app(self, name: str, application_id: int) -> Optional[Service]:
        return self.db.query(Service).filter(
            Service.name == name,
            Service.application_id == application_id
        ).first()
    
    def create(self, name: str, application_id: int) -> Service:
        service = Service(name=name, application_id=application_id)
        self.db.add(service)
        self.db.flush()
        return service