from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional

from app.database import get_db
from app.models.business import Business
from app.models.citation import Citation, CitationTrend
from app.services.citation_tracker import CitationTrackerService

router = APIRouter()


class TrackRequest(BaseModel):
    business_id: int
    queries: list[str]
    engines: Optional[list[str]] = None


class CitationResponse(BaseModel):
    id: int
    business_id: int
    ai_engine: str
    query: str
    cited: int
    position: Optional[int]
    snippet: Optional[str]
    url_cited: Optional[str]

    class Config:
        from_attributes = True


class TrendResponse(BaseModel):
    id: int
    business_id: int
    period: str
    total_queries_checked: int
    total_citations: int
    citation_rate: float
    engines_breakdown: Optional[dict]

    class Config:
        from_attributes = True


class TrackingResult(BaseModel):
    citations: list[CitationResponse]
    summary: dict


@router.post("/track", response_model=TrackingResult)
async def track_citations(data: TrackRequest, db: AsyncSession = Depends(get_db)):
    business = await db.get(Business, data.business_id)
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    service = CitationTrackerService()
    results = await service.track(
        business=business,
        queries=data.queries,
        engines=data.engines,
    )

    saved_citations = []
    for c in results["citations"]:
        citation = Citation(
            business_id=business.id,
            ai_engine=c["engine"],
            query=c["query"],
            cited=c["cited"],
            position=c.get("position"),
            snippet=c.get("snippet"),
            url_cited=c.get("url_cited"),
        )
        db.add(citation)
        await db.flush()
        await db.refresh(citation)
        saved_citations.append(citation)

    return TrackingResult(
        citations=saved_citations,
        summary=results["summary"],
    )


@router.get("/history/{business_id}", response_model=list[CitationResponse])
async def citation_history(business_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Citation)
        .where(Citation.business_id == business_id)
        .order_by(Citation.checked_at.desc())
        .limit(100)
    )
    return result.scalars().all()


@router.get("/trends/{business_id}", response_model=list[TrendResponse])
async def citation_trends(business_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(CitationTrend)
        .where(CitationTrend.business_id == business_id)
        .order_by(CitationTrend.period.desc())
    )
    return result.scalars().all()
