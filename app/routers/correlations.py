from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db import get_db
from app.services.analytics import meetings_vs_sla

router = APIRouter(prefix="/correlations", tags=["correlations"])

@router.get("/meetings-vs-sla")
def meetings_vs_sla_endpoint(team: str | None = None, days: int = 30, db: Session = Depends(get_db)):
    return meetings_vs_sla(db, team=team, days=days)
