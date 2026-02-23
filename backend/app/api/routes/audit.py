from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from pydantic import BaseModel
from typing import Optional

from app.database import get_db
from app.models.business import Business
from app.models.audit import AuditReport
from app.services.geo_audit import GEOAuditService

router = APIRouter()


class AuditRequest(BaseModel):
    business_id: int
    engines: Optional[list[str]] = None  # defaults to all


class AuditResponse(BaseModel):
    id: int
    business_id: int
    overall_score: float
    ai_visibility_score: float
    content_quality_score: float
    structured_data_score: float
    authority_score: float
    findings: Optional[list[dict]]
    recommendations: Optional[list[dict]]
    ai_engines_checked: Optional[list[str]]

    class Config:
        from_attributes = True


@router.post("/run", response_model=AuditResponse)
async def run_audit(data: AuditRequest, db: AsyncSession = Depends(get_db)):
    business = await db.get(Business, data.business_id)
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    service = GEOAuditService()
    report = await service.run_audit(business, engines=data.engines)

    db_report = AuditReport(
        business_id=business.id,
        overall_score=report["overall_score"],
        ai_visibility_score=report["ai_visibility_score"],
        content_quality_score=report["content_quality_score"],
        structured_data_score=report["structured_data_score"],
        authority_score=report["authority_score"],
        findings=report["findings"],
        recommendations=report["recommendations"],
        ai_engines_checked=report["ai_engines_checked"],
    )
    db.add(db_report)
    await db.flush()
    await db.refresh(db_report)
    return db_report


@router.get("/history/{business_id}", response_model=list[AuditResponse])
async def audit_history(business_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(AuditReport)
        .where(AuditReport.business_id == business_id)
        .order_by(AuditReport.created_at.desc())
    )
    return result.scalars().all()
