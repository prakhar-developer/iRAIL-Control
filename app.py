from fastapi import FastAPI, HTTPException, Query
import requests
import os
from dotenv import load_dotenv
from fastapi.middleware.cors import CORSMiddleware

load_dotenv()
app = FastAPI(title="Indian Railways Live Tracker API 🚆")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

RAILRADAR_API_KEY = os.getenv("RAILRADAR_API_KEY")
BASE_URL = "https://railradar.in/api/v1/trains/live-map"


@app.get("/api/trains/live")
def get_live_trains(
    zone: str | None = Query(None, description="Filter by zone"),
    division: str | None = Query(None, description="Filter by division"),
    limit: int = Query(10000, description="Max trains to return (default=10000)"),
    min_lat: float | None = Query(None, description="Minimum latitude for map bounds"),
    max_lat: float | None = Query(None, description="Maximum latitude for map bounds"),
    min_lng: float | None = Query(None, description="Minimum longitude for map bounds"),
    max_lng: float | None = Query(None, description="Maximum longitude for map bounds")
):
    try:
        # enforce hard cap
        limit = min(limit, 10000)

        headers = {"X-API-Key": RAILRADAR_API_KEY}
        response = requests.get(BASE_URL, headers=headers, timeout=15)

        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="RailRadar API error")

        data = response.json()
        trains = data.get("data") or data.get("trains") or []

        # case-insensitive filters
        if zone:
            trains = [
                t for t in trains
                if str(t.get("zone", "")).strip().lower() == zone.strip().lower()
            ]
        if division:
            trains = [
                t for t in trains
                if str(t.get("division", "")).strip().lower() == division.strip().lower()
            ]

        # bounds filter
        if min_lat is not None and max_lat is not None and min_lng is not None and max_lng is not None:
            trains = [
                t for t in trains
                if min_lat <= float(t.get("current_lat", 0)) <= max_lat
                and min_lng <= float(t.get("current_lng", 0)) <= max_lng
            ]

        trains = trains[:limit]

        return {
            "count": len(trains),
            "filters": {
                "zone": zone,
                "division": division,
                "limit": limit,
                "min_lat": min_lat,
                "max_lat": max_lat,
                "min_lng": min_lng,
                "max_lng": max_lng
            },
            "data": trains,
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")
    
@app.get("/api/trains/search")
def search_train(
    query: str = Query(..., description="Train number or name")
):
    try:
        headers = {"X-API-Key": RAILRADAR_API_KEY}
        url = f"https://railradar.in/api/v1/trains/search?query={query}"
        response = requests.get(url, headers=headers, timeout=15)

        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="RailRadar API error")

        return response.json()

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")