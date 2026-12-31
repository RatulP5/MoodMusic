import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from backend.db import get_all_tracks

tracks = []
vec = None
tfidf = None
valences = None


def build_index():
    global tracks, vec, tfidf, valences
    tracks = get_all_tracks()
    if not tracks:
        print("No tracks in DB.")
        return

    # 1. Text vectors (TF-IDF)
    corpus = [f"{t.get('tags', '')} {t['lyrics']}" for t in tracks]
    vec = TfidfVectorizer(stop_words="english", max_features=5000)
    tfidf = vec.fit_transform(corpus)

    # 2. Mood numbers: valence only (0.0 to 1.0)
    valences = np.array([t["valence"] for t in tracks], dtype=np.float32)

    print(f"Indexed {len(tracks)} tracks.")


def recommend(query_text="", target_v=0.5, top_k=10):
    if not tracks:
        build_index()

    mood_sim = 1.0 - np.abs(valences - target_v)

    if query_text.strip():
        text_sim = cosine_similarity(vec.transform([query_text]), tfidf).flatten()
        scores = 0.5 * text_sim + 0.5 * mood_sim
    else:
        scores = mood_sim

    top_idx = np.argsort(scores)[::-1][:top_k]

    results = []
    for i in top_idx:
        t = tracks[int(i)]
        results.append({
            "id": str(t["id"]),
            "score": round(float(scores[i]), 3),
            "name": t.get("title", ""),
            "artist": t.get("artist", ""),
            "preview": t.get("preview", ""),
            "artwork": t.get("artwork", ""),
            "valence": t.get("valence"),
        })
    return results


def recommend_similar(track_id: str, top_k=10):
    if not tracks:
        build_index()
    idx = next((i for i, t in enumerate(tracks) if str(t["id"]) == str(track_id)), None)
    if idx is None:
        return []

    text_sim = cosine_similarity(tfidf[idx], tfidf).flatten()
    mood_sim = 1.0 - np.abs(valences - valences[idx])

    scores = 0.5 * text_sim + 0.5 * mood_sim
    scores[idx] = -1  # exclude the song itself

    top_idx = np.argsort(scores)[::-1][:top_k]
    return [
        {
            "id": str(tracks[int(i)]["id"]),
            "score": round(float(scores[i]), 3),
            "name": tracks[int(i)].get("title", ""),
            "artist": tracks[int(i)].get("artist", ""),
            "preview": tracks[int(i)].get("preview", ""),
            "artwork": tracks[int(i)].get("artwork", ""),
        }
        for i in top_idx
    ]


def get_lyrics(track_id: str):
    if not tracks:
        build_index()
    for track in tracks:
        if str(track["id"]) == str(track_id):
            return track["lyrics"]
    return None