from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional

from app.database import get_db
from app.models.business import Business
from app.models.content import ContentSuggestion
from app.services.content_optimizer import ContentOptimizerService

router = APIRouter()


class OptimizeRequest(BaseModel):
    business_id: int
    content_type: str  # blog, faq, landing_page, product_desc
    title: Optional[str] = None
    original_content: str
    target_queries: Optional[list[str]] = None


class ContentResponse(BaseModel):
    id: int
    business_id: int
    content_type: str
    title: Optional[str]
    original_content: Optional[str]
    optimized_content: Optional[str]
    optimization_notes: Optional[list[dict]]
    geo_score_before: float
    geo_score_after: float
    target_queries: Optional[list[str]]

    class Config:
        from_attributes = True


@router.post("/optimize", response_model=ContentResponse)
async def optimize_content(data: OptimizeRequest, db: AsyncSession = Depends(get_db)):
    business = await db.get(Business, data.business_id)
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    service = ContentOptimizerService()
    result = await service.optimize(
        business=business,
        content_type=data.content_type,
        original_content=data.original_content,
        title=data.title,
        target_queries=data.target_queries,
    )

    suggestion = ContentSuggestion(
        business_id=business.id,
        content_type=data.content_type,
        title=data.title,
        original_content=data.original_content,
        optimized_content=result["optimized_content"],
        optimization_notes=result["notes"],
        geo_score_before=result["score_before"],
        geo_score_after=result["score_after"],
        target_queries=data.target_queries,
    )
    db.add(suggestion)
    await db.flush()
    await db.refresh(suggestion)
    return suggestion


@router.get("/suggestions/{business_id}", response_model=list[ContentResponse])
async def list_suggestions(business_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(ContentSuggestion)
        .where(ContentSuggestion.business_id == business_id)
        .order_by(ContentSuggestion.created_at.desc())
    )
    return result.scalars().all()


class GenerateRequest(BaseModel):
    business_id: int
    content_type: str
    topic: str
    target_queries: Optional[list[str]] = None


@router.post("/generate", response_model=ContentResponse)
async def generate_content(data: GenerateRequest, db: AsyncSession = Depends(get_db)):
    business = await db.get(Business, data.business_id)
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    service = ContentOptimizerService()
    result = await service.generate(
        business=business,
        content_type=data.content_type,
        topic=data.topic,
        target_queries=data.target_queries,
    )

    suggestion = ContentSuggestion(
        business_id=business.id,
        content_type=data.content_type,
        title=data.topic,
        original_content=None,
        optimized_content=result["content"],
        optimization_notes=result["notes"],
        geo_score_before=0.0,
        geo_score_after=result["estimated_score"],
        target_queries=data.target_queries,
    )
    db.add(suggestion)
    await db.flush()
    await db.refresh(suggestion)
    return suggestion
