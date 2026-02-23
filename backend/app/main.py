from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.database import init_db
from app.api.routes import business, audit, content, citations, competitors, structured_data, brand_authority

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title=settings.app_name,
    description="Generative Engine Optimization platform for SMBs",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register routers
app.include_router(business.router, prefix="/api/businesses", tags=["Businesses"])
app.include_router(audit.router, prefix="/api/audit", tags=["AI Visibility Audit"])
app.include_router(content.router, prefix="/api/content", tags=["Content Optimization"])
app.include_router(citations.router, prefix="/api/citations", tags=["Citation Tracking"])
app.include_router(competitors.router, prefix="/api/competitors", tags=["Competitor Analysis"])
app.include_router(structured_data.router, prefix="/api/structured-data", tags=["Structured Data"])
app.include_router(brand_authority.router, prefix="/api/brand-authority", tags=["Brand Authority"])


@app.get("/api/health")
async def health_check():
    return {"status": "healthy", "version": "0.1.0"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host=settings.host, port=settings.port, reload=True)
