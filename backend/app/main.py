"""FastAPI app entry point. Start it with: uvicorn app.main:app --reload"""
from fastapi import FastAPI

from app.api import health

app = FastAPI(title="Cinelog", description="Track the movies and shows I watch.")

# Every endpoint lives under /api, so later the frontend and the API can share
# one address without their routes clashing.
app.include_router(health.router, prefix="/api")
