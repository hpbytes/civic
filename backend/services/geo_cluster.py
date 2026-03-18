import math
from typing import List, Dict


def haversine_meters(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    radius = 6371000
    p1 = math.radians(lat1)
    p2 = math.radians(lat2)
    d_lat = math.radians(lat2 - lat1)
    d_lon = math.radians(lon2 - lon1)

    a = math.sin(d_lat / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(d_lon / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return radius * c


def detect_cluster(complaints: List[Dict], radius_meters: int = 500, threshold: int = 4) -> Dict:
    for pivot in complaints:
        if pivot.get("latitude") is None or pivot.get("longitude") is None:
            continue

        nearby = []
        for item in complaints:
            if item.get("latitude") is None or item.get("longitude") is None:
                continue

            distance = haversine_meters(
                float(pivot["latitude"]),
                float(pivot["longitude"]),
                float(item["latitude"]),
                float(item["longitude"]),
            )
            if distance <= radius_meters:
                nearby.append(item)

        if len(nearby) >= threshold:
            category = nearby[0].get("category", "General")
            area = nearby[0].get("location", "Unknown area")
            return {
                "cluster_detected": True,
                "count": len(nearby),
                "category": category,
                "area": area,
                "message": f"Cluster detected: {len(nearby)} {category} complaints in {area}",
            }

    return {
        "cluster_detected": False,
        "count": 0,
        "category": None,
        "area": None,
        "message": "No active clusters",
    }
