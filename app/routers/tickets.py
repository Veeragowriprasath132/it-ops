from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from ..db import get_db
from ..models import FactTicketsDaily
from typing import List
from app.services.analytics import top_category_anomalies

router = APIRouter(prefix="/tickets", tags=["tickets"])

@router.get("/breaches")
def get_breaches(
    days: int = Query(30, description="Days to look back"),
    group_by: str = Query("category", description="Group by field"),
    db: Session = Depends(get_db)
):
    # Mock: return breaches grouped
    breaches = db.query(FactTicketsDaily).filter(FactTicketsDaily.sla_met == False).all()
    grouped = {}
    for b in breaches:
        key = getattr(b, group_by, "Unknown") if hasattr(b, group_by) else "Unknown"
        grouped[key] = grouped.get(key, 0) + 1
    return grouped


@router.get("/anomalies")
def anomalies(period: int = 30, db: Session = Depends(get_db)):
    return top_category_anomalies(db, days=period, top_k=3)
