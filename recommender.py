import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from db import get_all_tracks

tracks = []
vec = None
tfidf = None
mood = None


def build_index():
    global tracks, vec, tfidf, mood
    tracks = get_all_tracks()
    if not tracks:
        print("No tracks in DB.")
        return

    # 1. Text vectors (TF-IDF)
    corpus = [f"{t.get('tags', '')} {t['lyrics']}" for t in tracks]
    vec = TfidfVectorizer(stop_words="english", max_features=5000)
    tfidf = vec.fit_transform(corpus)

    # 2. Mood numbers: [valence, normalized energy]
    v = np.array([t["valence"] for t in tracks], dtype=np.float32)
    e = np.array([t["energy"] if t["energy"] is not None else 0.5 for t in tracks], dtype=np.float32)
    e = (e - e.min()) / (e.max() - e.min() + 1e-8)
    mood = np.column_stack((v, e))

    print(f"Indexed {len(tracks)} tracks.")


def recommend(query_text="", target_v=0.5, target_e=0.5, top_k=10):
    if not tracks:
        build_index()

    if query_text.strip():
        text_sim = cosine_similarity(vec.transform([query_text]), tfidf).flatten()
        dist = np.linalg.norm(mood - [target_v, target_e], axis=1)
        mood_sim = 1 - (dist / np.sqrt(2))
        scores = 0.5 * text_sim + 0.5 * mood_sim
    else:
        dist = np.linalg.norm(mood - [target_v, target_e], axis=1)
        scores = 1 - (dist / np.sqrt(2))

    top_idx = np.argsort(scores)[::-1][:top_k]

    results = []
    for i in top_idx:
        t = tracks[int(i)]
        results.append({
            "id": t["id"],
            "score": round(float(scores[i]), 3),
            "name": t.get("title", ""),
            "artist": t.get("artist", ""),
            "preview": t.get("preview", ""),
            "artwork": t.get("artwork", ""),
            "valence": t.get("valence"),
            "energy": t.get("energy"),
        })
    return results

def recommend_similar(track_id: str, top_k=10):
    if not tracks:
        build_index()
    idx = next((i for i, t in enumerate(tracks) if str(t["id"]) == str(track_id)), None)
    if idx is None:
        return []

    text_sim = cosine_similarity(tfidf[idx], tfidf).flatten()
    dist = np.linalg.norm(mood - mood[idx], axis=1)
    mood_sim = 1 - (dist / np.sqrt(2))

    scores = 0.5 * text_sim + 0.5 * mood_sim
    scores[idx] = -1  # exclude the song itself

    top_idx = np.argsort(scores)[::-1][:top_k]
    return [
        {
            "id": tracks[int(i)]["id"],
            "score": round(float(scores[i]), 3),
            "name": tracks[int(i)].get("title", ""),
            "artist": tracks[int(i)].get("artist", ""),
            "preview": tracks[int(i)].get("preview", ""),
            "artwork": tracks[int(i)].get("artwork", ""),
        }
        for i in top_idx
    ]

def get_lyrics(track_id: int):
    if not tracks:
        build_index()
    t = None
    for track in tracks:
        if str(track["id"]) == str(track_id):
            t = track
            break
    return t["lyrics"] if t else None