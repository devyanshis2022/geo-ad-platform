from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, JSON
from sqlalchemy.sql import func
from app.database import Base


class Competitor(Base):
    __tablename__ = "competitors"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id"), nullable=False)
    competitor_name = Column(String(255), nullable=False)
    competitor_url = Column(String(500), nullable=False)
    geo_score = Column(Float, default=0.0)
    citation_rate = Column(Float, default=0.0)
    strengths = Column(JSON, nullable=True)
    weaknesses = Column(JSON, nullable=True)
    comparison_data = Column(JSON, nullable=True)
    analyzed_at = Column(DateTime(timezone=True), server_default=func.now())
