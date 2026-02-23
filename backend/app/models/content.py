from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, JSON
from sqlalchemy.sql import func
from app.database import Base


class ContentSuggestion(Base):
    __tablename__ = "content_suggestions"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id"), nullable=False)
    content_type = Column(String(50), nullable=False)  # blog, faq, landing_page, product_desc
    title = Column(String(500), nullable=True)
    original_content = Column(Text, nullable=True)
    optimized_content = Column(Text, nullable=True)
    optimization_notes = Column(JSON, nullable=True)
    geo_score_before = Column(Float, default=0.0)
    geo_score_after = Column(Float, default=0.0)
    target_queries = Column(JSON, nullable=True)  # AI queries this should rank for
    created_at = Column(DateTime(timezone=True), server_default=func.now())
