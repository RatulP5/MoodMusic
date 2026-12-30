import time
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

import recommender

LAST_REFRESH = 0
DAY_SECONDS = 86400


def refresh_if_needed():
    global LAST_REFRESH
    if time.time() - LAST_REFRESH > DAY_SECONDS:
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
    target_e: float = 0.5
    top_k: int = 10


@app.get("/")
def health():
    return {"status": "ok", "indexed_tracks": len(recommender.tracks)}


@app.post("/recommend")
def get_recommendations(q: MoodQuery):
    refresh_if_needed()
    results = recommender.recommend(
        query_text=q.text,
        target_v=q.target_v,
        target_e=q.target_e,
        top_k=q.top_k,
    )
    return {"query": q.text, "count": len(results), "results": results}

@app.get("/popular")
def get_popular(limit: int = 50):
    refresh_if_needed()
    return [
        {
            "id": t["id"],
            "name": t.get("title", ""),
            "artist": t.get("artist", ""),
            "preview": t.get("preview", "") or t.get("preview_url", ""),
            "artwork": t.get("artwork", "") or t.get("artwork_url", ""),
        }
        for t in recommender.tracks[:limit]
    ]


@app.get("/tracks/{track_id}/similar")
def get_similar(track_id: str, top_k: int = 10):
    return recommender.recommend_similar(track_id, top_k=top_k)

from fastapi import FastAPI, HTTPException

@app.get("/tracks/{track_id}/lyrics")
def read_lyrics(track_id: str):
    lyrics = recommender.get_lyrics(track_id)
    if lyrics is None:
        raise HTTPException(status_code=404, detail="Track not found")
    return {"id": track_id, "lyrics": lyrics}