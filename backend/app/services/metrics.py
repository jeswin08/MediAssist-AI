from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

from app.models import UsageLog as Log


def monitoring(db: Session) -> dict:
    route = Log.trace["route"].astext
    counts = dict(
        db.execute(
            select(route, func.count()).where(route.is_not(None)).group_by(route)
        ).all()
    )
    nodes = db.execute(
        text("""SELECT key,avg(value::float) FROM usage_logs
 CROSS JOIN LATERAL jsonb_each_text(trace->'timings') GROUP BY key""")
    )
    flagged = db.scalars(
        select(Log).filter_by(flagged=True).order_by(Log.created_at.desc()).limit(20)
    )
    return {
        "flagged_count": db.scalar(select(func.count(Log.id)).where(Log.flagged)),
        "route_counts": counts,
        "node_ms": {k: round(v, 2) for k, v in nodes},
        "flagged_answers": [
            {
                "id": str(row.id),
                "created_at": row.created_at.isoformat(),
                "route": (row.trace or {}).get("route"),
                "answer": (row.trace or {}).get("review")
                or "Generated content withheld",
            }
            for row in flagged
        ],
    }
