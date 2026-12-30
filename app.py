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