from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional
import json

from app.database import get_db
from app.models.business import Business

router = APIRouter()


class BusinessCreate(BaseModel):
    name: str
    url: str
    industry: Optional[str] = None
    description: Optional[str] = None
    location: Optional[str] = None
    target_keywords: Optional[list[str]] = None


class BusinessResponse(BaseModel):
    id: int
    name: str
    url: str
    industry: Optional[str]
    description: Optional[str]
    location: Optional[str]
    target_keywords: Optional[list[str]]
    geo_score: float

    class Config:
        from_attributes = True


@router.post("/", response_model=BusinessResponse)
async def create_business(data: BusinessCreate, db: AsyncSession = Depends(get_db)):
    business = Business(
        name=data.name,
        url=data.url,
        industry=data.industry,
        description=data.description,
        location=data.location,
        target_keywords=json.dumps(data.target_keywords) if data.target_keywords else None,
    )
    db.add(business)
    await db.flush()
    await db.refresh(business)
    return _to_response(business)


@router.get("/", response_model=list[BusinessResponse])
async def list_businesses(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Business).order_by(Business.created_at.desc()))
    businesses = result.scalars().all()
    return [_to_response(b) for b in businesses]


@router.get("/{business_id}", response_model=BusinessResponse)
async def get_business(business_id: int, db: AsyncSession = Depends(get_db)):
    business = await db.get(Business, business_id)
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")
    return _to_response(business)


@router.delete("/{business_id}")
async def delete_business(business_id: int, db: AsyncSession = Depends(get_db)):
    business = await db.get(Business, business_id)
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")
    await db.delete(business)
    return {"message": "Business deleted"}


def _to_response(business: Business) -> BusinessResponse:
    keywords = None
    if business.target_keywords:
        try:
            keywords = json.loads(business.target_keywords)
        except (json.JSONDecodeError, TypeError):
            keywords = []
    return BusinessResponse(
        id=business.id,
        name=business.name,
        url=business.url,
        industry=business.industry,
        description=business.description,
        location=business.location,
        target_keywords=keywords,
        geo_score=business.geo_score or 0.0,
    )
