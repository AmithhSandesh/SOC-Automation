from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, Text, ForeignKey, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class User(Base):
    """User model for authentication"""
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Alert(Base):
    """Alert model for security events"""
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    alert_id = Column(String, unique=True, index=True, nullable=False)
    source = Column(String, index=True)  # wazuh, elasticsearch, etc.
    severity = Column(String, index=True)
    title = Column(String, nullable=False)
    description = Column(Text)
    raw_data = Column(JSON)
    enriched_data = Column(JSON)
    ml_score = Column(Float)
    ml_classification = Column(String)
    status = Column(String, default="open", index=True)  # open, investigating, closed
    assigned_to = Column(Integer, ForeignKey("users.id"))
    case_id = Column(Integer, ForeignKey("cases.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    case = relationship("Case", back_populates="alerts")
    playbook_executions = relationship("PlaybookExecution", back_populates="alert")


class ThreatIntel(Base):
    """Threat intelligence data"""
    __tablename__ = "threat_intel"

    id = Column(Integer, primary_key=True, index=True)
    ioc_type = Column(String, index=True)  # ip, domain, hash, url
    ioc_value = Column(String, index=True, nullable=False)
    source = Column(String, index=True)  # misp, virustotal, otx
    threat_level = Column(String)
    tags = Column(JSON)
    intel_metadata = Column(JSON)
    first_seen = Column(DateTime(timezone=True), server_default=func.now())
    last_seen = Column(DateTime(timezone=True), onupdate=func.now())


class Case(Base):
    """Incident case management"""
    __tablename__ = "cases"

    id = Column(Integer, primary_key=True, index=True)
    case_id = Column(String, unique=True, index=True, nullable=False)
    title = Column(String, nullable=False)
    description = Column(Text)
    severity = Column(String, index=True)
    status = Column(String, default="open", index=True)
    assigned_to = Column(Integer, ForeignKey("users.id"))
    thehive_case_id = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    closed_at = Column(DateTime(timezone=True))
    
    # Relationships
    alerts = relationship("Alert", back_populates="case")


class PlaybookExecution(Base):
    """SOAR playbook execution records"""
    __tablename__ = "playbook_executions"

    id = Column(Integer, primary_key=True, index=True)
    execution_id = Column(String, unique=True, index=True, nullable=False)
    playbook_name = Column(String, index=True, nullable=False)
    alert_id = Column(Integer, ForeignKey("alerts.id"))
    status = Column(String, default="running", index=True)  # running, completed, failed
    steps_executed = Column(JSON)
    results = Column(JSON)
    error_message = Column(Text)
    started_at = Column(DateTime(timezone=True), server_default=func.now())
    completed_at = Column(DateTime(timezone=True))
    
    # Relationships
    alert = relationship("Alert", back_populates="playbook_executions")


class CorrelationRule(Base):
    """Event correlation rules"""
    __tablename__ = "correlation_rules"

    id = Column(Integer, primary_key=True, index=True)
    rule_id = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    description = Column(Text)
    conditions = Column(JSON, nullable=False)
    time_window = Column(Integer)  # seconds
    threshold = Column(Integer)
    severity = Column(String)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class MLModel(Base):
    """Machine learning model metadata"""
    __tablename__ = "ml_models"

    id = Column(Integer, primary_key=True, index=True)
    model_id = Column(String, unique=True, index=True, nullable=False)
    model_type = Column(String, nullable=False)  # anomaly_detection, classification
    model_path = Column(String, nullable=False)
    version = Column(String)
    accuracy = Column(Float)
    precision = Column(Float)
    recall = Column(Float)
    f1_score = Column(Float)
    training_data_size = Column(Integer)
    is_active = Column(Boolean, default=True)
    trained_at = Column(DateTime(timezone=True), server_default=func.now())
    model_metadata = Column(JSON)
