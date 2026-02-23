from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from app.database import get_db
from app.models.business import Business
from app.services.brand_authority import BrandAuthorityService

router = APIRouter()


class AuthorityRequest(BaseModel):
    business_id: int


class AuthoritySignal(BaseModel):
    source: str
    signal_type: str  # mention, backlink, review, citation
    score: float
    details: str
    url: Optional[str] = None


class AuthorityResponse(BaseModel):
    overall_score: float
    trust_score: float
    expertise_score: float
    prominence_score: float
    signals: list[AuthoritySignal]
    recommendations: list[dict]
    score_breakdown: dict


@router.post("/score", response_model=AuthorityResponse)
async def calculate_brand_authority(data: AuthorityRequest, db: AsyncSession = Depends(get_db)):
    business = await db.get(Business, data.business_id)
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    service = BrandAuthorityService()
    result = await service.calculate(business=business)

    # Update business GEO score
    business.geo_score = result["overall_score"]
    await db.flush()

    return AuthorityResponse(
        overall_score=result["overall_score"],
        trust_score=result["trust_score"],
        expertise_score=result["expertise_score"],
        prominence_score=result["prominence_score"],
        signals=result["signals"],
        recommendations=result["recommendations"],
        score_breakdown=result["score_breakdown"],
    )
