from sqlalchemy.orm import Session
from models import Application
from typing import Optional

class ApplicationRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_name(self, name: str) -> Optional[Application]:
        return self.db.query(Application).filter(Application.name == name).first()
    
    def create(self, name: str) -> Application:
        app = Application(name=name)
        self.db.add(app)
        self.db.flush()
        return app