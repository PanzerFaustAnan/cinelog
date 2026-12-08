"""Health check: is the API up, and can it reach the database?"""
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session

from app.database import get_db

router = APIRouter()


@router.get("/health")
def health(db: Session = Depends(get_db)):
    try:
        # The smallest possible query. If it works, the connection works.
        db.execute(text("SELECT 1"))
    except OperationalError:
        # The API itself is fine but the database is not reachable.
        # 503 = "service unavailable", the standard code for this.
        return JSONResponse(
            status_code=503,
            content={"status": "error", "database": "unreachable"},
        )
    return {"status": "ok", "database": "connected"}
