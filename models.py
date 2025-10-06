from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, UniqueConstraint
from sqlalchemy.orm import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()

class Application(Base):
    __tablename__ = "applications"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    services = relationship("Service", back_populates="application", cascade="all, delete-orphan")
    schema_versions = relationship("SchemaVersion", back_populates="application", cascade="all, delete-orphan")

class Service(Base):
    __tablename__ = "services"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    application = relationship("Application", back_populates="services")
    schema_versions = relationship("SchemaVersion", back_populates="service", cascade="all, delete-orphan")
    
    __table_args__ = (UniqueConstraint('name', 'application_id', name='_service_app_uc'),)

class SchemaVersion(Base):
    __tablename__ = "schema_versions"
    
    id = Column(Integer, primary_key=True, index=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False)
    service_id = Column(Integer, ForeignKey("services.id"), nullable=True)
    version = Column(Integer, nullable=False)
    format = Column(String, nullable=False)  # 'json' or 'yaml'
    sha256 = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    application = relationship("Application", back_populates="schema_versions")
    service = relationship("Service", back_populates="schema_versions")
    
    __table_args__ = (UniqueConstraint('application_id', 'service_id', 'version', name='_version_uc'),)