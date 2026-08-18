import uuid
from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, DateTime, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.types import Uuid
from app.db.session import Base

class Brand(Base):
    __tablename__ = "brands"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String(100), nullable=False)
    domain = Column(String(255), unique=True, nullable=False, index=True)
    logo_url = Column(String(500), nullable=True)
    reference_screenshot_path = Column(String(500), nullable=True)
    reference_dom_hash = Column(String(64), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    scans = relationship("Scan", back_populates="brand_match")


class Scan(Base):
    __tablename__ = "scans"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    url = Column(String(2048), nullable=False)
    domain = Column(String(255), nullable=False, index=True)
    status = Column(String(50), default="PENDING", nullable=False) # PENDING, RUNNING, COMPLETED, FAILED
    risk_score = Column(Float, nullable=True)                      # 0.0 - 100.0
    ml_probability = Column(Float, nullable=True)                  # 0.0 - 1.0
    brand_match_id = Column(Uuid(as_uuid=True), ForeignKey("brands.id"), nullable=True)
    brand_similarity_score = Column(Float, nullable=True)          # 0.0 - 100.0
    screenshot_path = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    completed_at = Column(DateTime, nullable=True)

    # Relationships
    brand_match = relationship("Brand", back_populates="scans")
    detail = relationship("ScanResultDetail", back_populates="scan", uselist=False, cascade="all, delete-orphan")
    reports = relationship("Report", back_populates="scan", cascade="all, delete-orphan")


class ScanResultDetail(Base):
    __tablename__ = "scan_result_details"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    scan_id = Column(Uuid(as_uuid=True), ForeignKey("scans.id", ondelete="CASCADE"), nullable=False, unique=True)
    
    # Store individual signal breakdowns in JSON format
    url_heuristics = Column(JSON, nullable=True)
    domain_intelligence = Column(JSON, nullable=True)
    content_heuristics = Column(JSON, nullable=True)
    form_heuristics = Column(JSON, nullable=True)
    visual_similarity = Column(JSON, nullable=True)
    
    # List of string reasons for flagging / explanation
    explanations = Column(JSON, nullable=True) 

    # Relationships
    scan = relationship("Scan", back_populates="detail")


class Report(Base):
    __tablename__ = "reports"

    id = Column(Uuid(as_uuid=True), primary_key=True, default=uuid.uuid4)
    scan_id = Column(Uuid(as_uuid=True), ForeignKey("scans.id", ondelete="CASCADE"), nullable=False)
    report_type = Column(String(10), nullable=False) # JSON, CSV, PDF
    file_path = Column(String(500), nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    scan = relationship("Scan", back_populates="reports")
