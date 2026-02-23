from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, JSON
from sqlalchemy.sql import func
from app.database import Base


class AuditReport(Base):
    __tablename__ = "audit_reports"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id"), nullable=False)
    overall_score = Column(Float, default=0.0)
    ai_visibility_score = Column(Float, default=0.0)
    content_quality_score = Column(Float, default=0.0)
    structured_data_score = Column(Float, default=0.0)
    authority_score = Column(Float, default=0.0)
    findings = Column(JSON, nullable=True)  # List of findings
    recommendations = Column(JSON, nullable=True)  # List of recommendations
    ai_engines_checked = Column(JSON, nullable=True)  # e.g. ["chatgpt", "perplexity", "google_ai"]
    created_at = Column(DateTime(timezone=True), server_default=func.now())
