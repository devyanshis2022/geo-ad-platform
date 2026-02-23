from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, JSON
from sqlalchemy.sql import func
from app.database import Base


class Citation(Base):
    __tablename__ = "citations"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id"), nullable=False)
    ai_engine = Column(String(50), nullable=False)  # chatgpt, perplexity, google_ai, copilot
    query = Column(Text, nullable=False)
    cited = Column(Integer, default=0)  # 1 = cited, 0 = not cited
    position = Column(Integer, nullable=True)  # Position in response if cited
    snippet = Column(Text, nullable=True)  # The citation text
    url_cited = Column(String(500), nullable=True)
    checked_at = Column(DateTime(timezone=True), server_default=func.now())


class CitationTrend(Base):
    __tablename__ = "citation_trends"

    id = Column(Integer, primary_key=True, index=True)
    business_id = Column(Integer, ForeignKey("businesses.id"), nullable=False)
    period = Column(String(20), nullable=False)  # e.g., "2026-02"
    total_queries_checked = Column(Integer, default=0)
    total_citations = Column(Integer, default=0)
    citation_rate = Column(Float, default=0.0)
    engines_breakdown = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
