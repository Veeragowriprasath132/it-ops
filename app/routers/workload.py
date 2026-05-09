from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from ..db import get_db
from ..models import FactWorkloadDaily
from typing import Dict

router = APIRouter(prefix="/workload", tags=["workload"])

@router.get("/summary")
def get_summary(
    days: int = Query(30, description="Days to look back"),
    group_by: str = Query("team", description="Group by field"),
    db: Session = Depends(get_db)
):
    workloads = db.query(FactWorkloadDaily).all()
    # Mock aggregation by employee (since no team in fact)
    summary = {}
    for w in workloads:
        key = w.employee_id.split('@')[0]  # mock team from email
        if key not in summary:
            summary[key] = {"meetings_avg": 0, "focus_avg": 0, "commits_avg": 0, "count": 0}
        summary[key]["meetings_avg"] += w.meetings_minutes
        summary[key]["focus_avg"] += w.focus_minutes
        summary[key]["commits_avg"] += w.github_commits
        summary[key]["count"] += 1
    
    # Average
    for k in summary:
        count = summary[k]["count"]
        summary[k]["meetings_avg"] /= count
        summary[k]["focus_avg"] /= count
        summary[k]["commits_avg"] /= count
        del summary[k]["count"]
    
    return summary
