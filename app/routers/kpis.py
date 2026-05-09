from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db import get_db
from ..services.analytics import compute_kpis
from ..services.insights import generate_insight_summary

router = APIRouter(prefix="/kpis", tags=["kpis"])

@router.get("/")
def get_kpis(db: Session = Depends(get_db)):
    kpis = compute_kpis(db)
    insight = generate_insight_summary({"kpis": kpis, "trends": {}})
    return {**kpis, **insight}
