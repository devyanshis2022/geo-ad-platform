from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional

from app.database import get_db
from app.models.business import Business
from app.models.competitor import Competitor
from app.services.competitor_analyzer import CompetitorAnalyzerService

router = APIRouter()


class AnalyzeRequest(BaseModel):
    business_id: int
    competitor_urls: list[str]


class CompetitorResponse(BaseModel):
    id: int
    business_id: int
    competitor_name: str
    competitor_url: str
    geo_score: float
    citation_rate: float
    strengths: Optional[list[dict]]
    weaknesses: Optional[list[dict]]
    comparison_data: Optional[dict]

    class Config:
        from_attributes = True


class ComparisonResult(BaseModel):
    business_score: float
    competitors: list[CompetitorResponse]
    insights: list[dict]


@router.post("/analyze", response_model=ComparisonResult)
async def analyze_competitors(data: AnalyzeRequest, db: AsyncSession = Depends(get_db)):
    business = await db.get(Business, data.business_id)
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    service = CompetitorAnalyzerService()
    result = await service.analyze(business=business, competitor_urls=data.competitor_urls)

    saved_competitors = []
    for comp in result["competitors"]:
        competitor = Competitor(
            business_id=business.id,
            competitor_name=comp["name"],
            competitor_url=comp["url"],
            geo_score=comp["geo_score"],
            citation_rate=comp["citation_rate"],
            strengths=comp["strengths"],
            weaknesses=comp["weaknesses"],
            comparison_data=comp["comparison_data"],
        )
        db.add(competitor)
        await db.flush()
        await db.refresh(competitor)
        saved_competitors.append(competitor)

    return ComparisonResult(
        business_score=result["business_score"],
        competitors=saved_competitors,
        insights=result["insights"],
    )


@router.get("/{business_id}", response_model=list[CompetitorResponse])
async def list_competitors(business_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Competitor)
        .where(Competitor.business_id == business_id)
        .order_by(Competitor.analyzed_at.desc())
    )
    return result.scalars().all()
