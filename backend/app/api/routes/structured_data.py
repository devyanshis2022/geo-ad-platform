from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel
from typing import Optional

from app.database import get_db
from app.models.business import Business
from app.services.structured_data import StructuredDataService

router = APIRouter()


class GenerateSchemaRequest(BaseModel):
    business_id: int
    schema_types: Optional[list[str]] = None  # LocalBusiness, Product, FAQ, Article, etc.
    page_content: Optional[str] = None


class SchemaResponse(BaseModel):
    schema_type: str
    json_ld: dict
    html_snippet: str
    validation_status: str
    recommendations: list[str]


class GenerateResult(BaseModel):
    schemas: list[SchemaResponse]
    overall_coverage: float
    missing_schemas: list[str]


@router.post("/generate", response_model=GenerateResult)
async def generate_structured_data(data: GenerateSchemaRequest, db: AsyncSession = Depends(get_db)):
    business = await db.get(Business, data.business_id)
    if not business:
        raise HTTPException(status_code=404, detail="Business not found")

    service = StructuredDataService()
    result = await service.generate(
        business=business,
        schema_types=data.schema_types,
        page_content=data.page_content,
    )

    return GenerateResult(
        schemas=result["schemas"],
        overall_coverage=result["coverage"],
        missing_schemas=result["missing_schemas"],
    )


class ValidateRequest(BaseModel):
    json_ld: dict


@router.post("/validate")
async def validate_schema(data: ValidateRequest):
    service = StructuredDataService()
    result = service.validate(data.json_ld)
    return result
