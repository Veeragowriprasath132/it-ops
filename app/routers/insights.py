from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from ..db import get_db
from ..services.analytics import compute_kpis, meetings_vs_sla, top_category_anomalies
from ..services.insights import generate_insight_summary

router = APIRouter(prefix="/insights", tags=["insights"])

@router.get("/generate")
def generate_insights(db: Session = Depends(get_db)):
    """Generate AI-powered insights (if LLM configured, else rule-based)."""
    kpis = compute_kpis(db)
    correlations = meetings_vs_sla(db)
    anomalies = top_category_anomalies(db)
    
    trends = {
        "correlations": correlations,
        "anomalies": anomalies,
    }
    
    return generate_insight_summary({"kpis": kpis, "trends": trends})