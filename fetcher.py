import time
import numpy as np
import requests
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
import io
import numpy as np
import requests
from pydub import AudioSegment

from db import get_existing_slugs, init_db, insert_track

headers = {"User-Agent": "MoodMusic v1.0 (https://github.com/RatulP5/MoodMusic)"}
sia = SentimentIntensityAnalyzer()


def get_valence(lyrics):
    lines = set(line.strip() for line in lyrics.splitlines() if len(line.strip()) > 3)
    scores = [s for line in lines if (s := sia.polarity_scores(line)["compound"]) != 0]
    if not scores:
        return None
    return round(((sum(scores) / len(scores)) + 1) / 2, 4)


def get_energy(url):
    if not url:
        return None
    try:
        r = requests.get(url, headers=headers, timeout=15)
        r.raise_for_status()

        audio = AudioSegment.from_file(io.BytesIO(r.content), format="m4a")
        audio = audio.set_channels(1).set_frame_rate(22050)

        samples = np.array(audio.get_array_of_samples(), dtype=np.float32)
        y = samples / float(1 << (8 * audio.sample_width - 1))

        rms = float(np.sqrt(np.mean(y ** 2)))
        return round(min(rms / 0.55, 1.0), 4)
    except Exception as e:
        print("ENERGY ERR:", e)
        return None


init_db()
slugs = get_existing_slugs()
added = 0

resp = requests.get("https://rss.marketingtools.apple.com/api/v2/us/music/most-played/100/songs.json", headers=headers)
ids = ",".join(item["id"] for item in resp.json()["feed"]["results"])

songs = requests.get("https://itunes.apple.com/lookup", headers=headers, params={"id": ids}).json()["results"]

for song in songs:
    title = song.get("trackName", "").strip()
    artist = song.get("artistName", "").strip()
    if not title or not artist:
        continue

    slug = f"{artist.lower()}::{title.lower()}"
    if slug in slugs:
        print(slug, "EXISTS")
        continue
    slugs.add(slug)

    try:
        resl = requests.get(
            "https://lrclib.net/api/search",
            headers=headers,
            params={"track_name": title, "artist_name": artist},
            timeout=10,
        ).json()
        lyrics = next((m["plainLyrics"] for m in resl if not m.get("instrumental") and m.get("plainLyrics")), None)
    except Exception as e:
        print("LYRICS ERR:", slug, e)
        continue
    time.sleep(0.4)

    if not lyrics:
        print("NO LYRICS:", slug)
        continue

    valence = get_valence(lyrics)
    if valence is None:
        print("SKIPPED (neutral):", slug)
        continue

    preview = song.get("previewUrl", "")
    artwork = song.get("artworkUrl100", "").replace("100x100bb", "600x600bb")
    energy = get_energy(preview)
    year = song.get("releaseDate", "")[:4]
    genre = song.get("primaryGenreName", "")

    if insert_track(f"apple:{song['trackId']}", title, artist, year, genre, lyrics, valence, preview, artwork, energy):
        added += 1
        print(f"[{added}] {artist} - {title} | v={valence} | e={energy}")

print(f"\nDone. Added {added} songs.")