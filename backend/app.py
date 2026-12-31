import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from backend import db, recommender

LAST_REFRESH = 0
DAY_SECONDS = 86400


def refresh_if_needed():
    global LAST_REFRESH
    if time.time() - LAST_REFRESH > DAY_SECONDS:
        db.init_db()
        recommender.build_index()
        LAST_REFRESH = time.time()


@asynccontextmanager
async def lifespan(app: FastAPI):
    refresh_if_needed()
    yield


app = FastAPI(title="MoodMusic API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class MoodQuery(BaseModel):
    text: str = ""
    target_v: float = 0.5
    top_k: int = 10


@app.get("/health")
def health():
    return {"status": "ok", "indexed_tracks": len(recommender.tracks)}


@app.post("/recommend")
def get_recommendations(q: MoodQuery):
    refresh_if_needed()
    results = recommender.recommend(
        query_text=q.text,
        target_v=q.target_v,
        top_k=q.top_k,
    )
    return {"query": q.text, "count": len(results), "results": results}


@app.get("/popular")
def get_popular(limit: int = 50):
    refresh_if_needed()
    return [
        {
            "id": str(t["id"]),
            "name": t.get("title", ""),
            "artist": t.get("artist", ""),
            "preview": t.get("preview", "") or t.get("preview_url", ""),
            "artwork": t.get("artwork", "") or t.get("artwork_url", ""),
        }
        for t in recommender.tracks[:limit]
    ]


@app.get("/tracks/{track_id}/similar")
def get_similar(track_id: str, top_k: int = 10):
    refresh_if_needed()
    return recommender.recommend_similar(track_id, top_k=top_k)


@app.get("/tracks/{track_id}/lyrics")
def read_lyrics(track_id: str):
    refresh_if_needed()
    lyrics = recommender.get_lyrics(track_id)
    if lyrics is None:
        raise HTTPException(status_code=404, detail="Track not found")
    return {"id": track_id, "lyrics": lyrics}


@app.get("/songs")
def get_all_songs():
    refresh_if_needed()
    return [
        {
            "id": str(t["id"]),
            "name": t.get("title", ""),
            "artist": t.get("artist", ""),
            "preview": t.get("preview", "") or t.get("preview_url", ""),
            "artwork": t.get("artwork", "") or t.get("artwork_url", ""),
        }
        for t in recommender.tracks
    ]


# Serve frontend/ at "/" (must stay at the bottom so API routes match first)
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")