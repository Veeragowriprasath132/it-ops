# full analytics service with correlations and anomalies
from __future__ import annotations
from datetime import date, timedelta
from typing import Dict, List
from sqlalchemy.orm import Session
from sqlalchemy import func, case
from app.models import FactTicketsDaily, FactWorkloadDaily, Ticket, Employee, DimTicket

def _pearson_r(xs: List[float], ys: List[float]) -> float:
    n = len(xs)
    if n == 0 or n != len(ys):
        return 0.0
    mx = sum(xs)/n
    my = sum(ys)/n
    num = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    denx = (sum((x-mx)**2 for x in xs) or 1e-9) ** 0.5
    deny = (sum((y-my)**2 for y in ys) or 1e-9) ** 0.5
    den = denx * deny
    return num/den if den else 0.0

def meetings_vs_sla(db: Session, team: str | None, days: int = 30) -> Dict:
    since = date.today() - timedelta(days=days)
    daily = (
        db.query(
            FactTicketsDaily.date.label("d"),
            Employee.team.label("team"),
            func.sum(case((FactTicketsDaily.status == "Resolved", 1), else_=0)).label("closed"),
            func.sum(case(((FactTicketsDaily.status == "Resolved") & (FactTicketsDaily.sla_met == False), 1), else_=0)).label("breaches"),
            func.sum(FactWorkloadDaily.meetings_minutes).label("meetings")
        )
        .join(Ticket, Ticket.ticket_id == FactTicketsDaily.ticket_id)
        .outerjoin(Employee, Employee.employee_id == Ticket.assignee_id)
        .outerjoin(
            FactWorkloadDaily,
            (FactWorkloadDaily.employee_id == Ticket.assignee_id) & (FactWorkloadDaily.date == FactTicketsDaily.date)
        )
        .filter(FactTicketsDaily.date >= since)
        .group_by("d", "team")
    )

    rows = daily.all()
    series: Dict[date, Dict[str, float]] = {}
    for d, t, closed, breaches, meetings in rows:
        if team and (t or "Unknown") != team:
            continue
        bucket = series.setdefault(d, {"closed": 0.0, "breaches": 0.0, "meetings": 0.0})
        bucket["closed"] += float(closed or 0)
        bucket["breaches"] += float(breaches or 0)
        bucket["meetings"] += float(meetings or 0)

    xs, ys = [], []
    for d, v in sorted(series.items()):
        closed = v["closed"]
        breach_rate = (v["breaches"]/closed) if closed > 0 else 0.0
        xs.append(v["meetings"])
        ys.append(breach_rate)

    r = _pearson_r(xs, ys) if xs else 0.0
    interp = (
        "Negative correlation (more meetings → fewer breaches)" if r < -0.2 else
        "Positive correlation (more meetings → more breaches)" if r > 0.2 else
        "Weak/no correlation"
    )
    return {"team": team or "All", "days": days, "pearson_r": round(r, 3), "n_days": len(xs), "interpretation": interp}

def top_category_anomalies(db: Session, days: int = 30, top_k: int = 3):
    since = date.today() - timedelta(days=days)
    q = (
        db.query(
            FactTicketsDaily.date.label("d"),
            Ticket.category.label("cat"),
            func.count(FactTicketsDaily.id).label("cnt")
        )
        .join(Ticket, Ticket.ticket_id == FactTicketsDaily.ticket_id)
        .filter(FactTicketsDaily.date >= since)
        .group_by("d", "cat")
    ).all()

    from collections import defaultdict
    by_cat = defaultdict(list)
    by_day_cat = defaultdict(lambda: defaultdict(int))
    days_set = set()
    for d, cat, cnt in q:
        cat = cat or "General"
        by_day_cat[cat][d] = int(cnt or 0)
        days_set.add(d)

    days_sorted = sorted(days_set)
    for cat, dd in by_day_cat.items():
        series = [dd.get(d, 0) for d in days_sorted]
        by_cat[cat] = series

    def _zscore(vals):
        n = len(vals)
        if n == 0:
            return [], 0, 0
        m = sum(vals)/n
        var = sum((v-m)**2 for v in vals)/n
        sd = var**0.5
        zs = [(v-m)/(sd or 1e-9) for v in vals]
        idx = max(range(n), key=lambda i: zs[i]) if n else 0
        return zs, idx, zs[idx] if n else 0

    spikes = []
    for cat, series in by_cat.items():
        zs, idx, zmax = _zscore(series)
        if not series:
            continue
        spikes.append({
            "category": cat,
            "z": round(zmax, 2),
            "date": str(days_sorted[idx]) if days_sorted else None,
            "count": series[idx] if days_sorted else 0,
        })

    spikes.sort(key=lambda x: x["z"], reverse=True)
    return spikes[:top_k]


def compute_kpis(db: Session) -> Dict[str, float]:
    """Simple KPI calculator (total tickets, sla rate, avg resolution hours)."""
    tickets = db.query(Ticket).join(DimTicket, Ticket.ticket_id == DimTicket.ticket_id).all()
    total = len(tickets)
    # For demo, assume all SLA met if resolved
    sla_met = sum(1 for t in tickets if t.resolved_at is not None)
    sla_rate = sla_met / total if total > 0 else 0.0
    resolutions = []
    for t in tickets:
        if t.resolved_at and t.dim_ticket.created_at:
            resolution_hours = (t.resolved_at - t.dim_ticket.created_at).total_seconds() / 3600
            resolutions.append(resolution_hours)
    avg_resolution = sum(resolutions) / len(resolutions) if resolutions else 0.0
    return {"total_tickets": total, "sla_rate": sla_rate, "avg_resolution_hours": avg_resolution}
