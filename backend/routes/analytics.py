from fastapi import APIRouter
from datetime import datetime, timedelta

from backend.database.db import get_cursor
from backend.services.geo_cluster import detect_cluster

router = APIRouter(tags=["analytics"])


@router.get("/analytics")
def get_analytics():
    seven_days_ago = (datetime.utcnow() - timedelta(days=7)).strftime("%Y-%m-%d %H:%M:%S")

    with get_cursor() as cursor:
        cursor.execute("SELECT COUNT(*) AS total FROM complaints")
        total = cursor.fetchone()["total"]

        cursor.execute("SELECT COUNT(*) AS pending FROM complaints WHERE status = 'Pending'")
        pending = cursor.fetchone()["pending"]

        cursor.execute("SELECT COUNT(*) AS resolved FROM complaints WHERE status = 'Resolved'")
        resolved = cursor.fetchone()["resolved"]

        cursor.execute(
            "SELECT created_at, resolved_at FROM complaints WHERE status = 'Resolved' AND resolved_at IS NOT NULL"
        )
        resolved_rows = cursor.fetchall()
        durations = []
        for row in resolved_rows:
            created_at = row["created_at"]
            resolved_at = row["resolved_at"]
            if isinstance(created_at, str):
                created_at = datetime.fromisoformat(created_at.replace("Z", ""))
            if isinstance(resolved_at, str):
                resolved_at = datetime.fromisoformat(resolved_at.replace("Z", ""))
            durations.append((resolved_at - created_at).total_seconds() / 3600)
        avg_hours = sum(durations) / len(durations) if durations else 0.0

        cursor.execute(
            "SELECT category, COUNT(*) AS count FROM complaints GROUP BY category ORDER BY count DESC"
        )
        category_stats = cursor.fetchall()

        cursor.execute(
            "SELECT location, COUNT(*) AS count FROM complaints GROUP BY location ORDER BY count DESC LIMIT 10"
        )
        ward_stats = cursor.fetchall()

        cursor.execute(
            """
            SELECT DATE(created_at) AS day, COUNT(*) AS count
            FROM complaints
            WHERE created_at >= %s
            GROUP BY day
            ORDER BY day ASC
            """,
            (seven_days_ago,),
        )
        weekly = cursor.fetchall()

        cursor.execute(
            """
            SELECT ticket_id, category, location, latitude, longitude
            FROM complaints
            WHERE created_at >= %s
            """,
            (seven_days_ago,),
        )
        geo_rows = cursor.fetchall()

    resolution_rate = (resolved / total * 100) if total else 0
    cluster = detect_cluster(geo_rows)

    return {
        "total_complaints": total,
        "pending_complaints": pending,
        "resolved_complaints": resolved,
        "resolution_rate": round(resolution_rate, 2),
        "average_resolution_time_hours": round(avg_hours, 2),
        "high_priority_alerts": 1 if cluster["cluster_detected"] else 0,
        "active_clusters": cluster,
        "complaints_per_category": category_stats,
        "complaints_per_ward": ward_stats,
        "weekly_trend": weekly,
        "heatmap_points": geo_rows,
    }
