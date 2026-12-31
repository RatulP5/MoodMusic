import time
from contextlib import asynccontextmanager
from pathlib import Path
import random
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from backend import db, recommender

@asynccontextmanager
async def lifespan(app: FastAPI):
    recommender.build_index()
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
    results = recommender.recommend(
        query_text=q.text,
        target_v=q.target_v,
        top_k=q.top_k,
    )
    return {"query": q.text, "count": len(results), "results": results}


@app.get("/home")
def get_home(limit: int = 50):
    sample = random.sample(
        recommender.tracks,
        min(limit, len(recommender.tracks)),
    )
    return [
        {
            "id": str(t["id"]),
            "name": t.get("title", ""),
            "artist": t.get("artist", ""),
            "preview": t.get("preview", "") or t.get("preview_url", ""),
            "artwork": t.get("artwork", "") or t.get("artwork_url", ""),
        }
        for t in sample
    ]


@app.get("/tracks/{track_id}/similar")
def get_similar(track_id: str, top_k: int = 10):
    return recommender.recommend_similar(track_id, top_k=top_k)


@app.get("/tracks/{track_id}/lyrics")
def read_lyrics(track_id: str):
    lyrics = recommender.get_lyrics(track_id)
    if lyrics is None:
        raise HTTPException(status_code=404, detail="Track not found")
    return {"id": track_id, "lyrics": lyrics}


@app.get("/songs")
def get_all_songs():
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


# Serve frontend/ at "/"
FRONTEND_DIR = Path(__file__).resolve().parent.parent / "frontend"
app.mount("/", StaticFiles(directory=FRONTEND_DIR, html=True), name="frontend")