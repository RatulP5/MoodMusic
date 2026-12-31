# MoodMusic

A lightweight, local-first music recommendation web app that matches songs to your mood using TF-IDF similarity and lyrical valence.

## Features
- **Mood Search:** Type how you feel to get ranked track recommendations based on lyrics, tags, and valence.
- **Song Details:** Listen to audio previews, view full lyrics, and discover similar tracks.
- **Browse & Search:** Explore the Popular list or live-search the full catalog.
- **Single-Origin Setup:** FastAPI serves both the REST API and the static frontend on one port.

## Screenshots

### Home & Popular Tracks
Search by mood or browse the Popular 50 sidebar.
![MoodMusic Home Screen](docs/home.png)

### Mood-Based Recommendations
Ranked matches scored by TF-IDF similarity and lyrical valence.
![Mood Recommendations](docs/rec.png)

### Song Detail & Similar Tracks
Preview audio, read full lyrics, and jump to similar songs.
![Song Detail View](docs/detail.png)

## Tech Stack
- **Backend:** FastAPI, Python (`sqlite3`), Scikit-learn (TF-IDF + cosine similarity)
- **Database:** SQLite (`data/tracks.db`)
- **Frontend:** HTML, CSS, JavaScript

## Data Sources & APIs
- **Apple Marketing Tools RSS Feed** — fetches the top 100 most-played songs chart.
- **iTunes Search & Lookup API** — retrieves track metadata, release year, genre, album artwork, and 30-second audio previews.
- **LRCLIB API** — fetches plain-text lyrics for each track.

## Project Structure
```text
MusRec/
├── backend/
│   ├── app.py          # FastAPI routes & static file serving
│   ├── db.py           # SQLite schema & helpers
│   ├── recommender.py  # TF-IDF & valence ranking logic
│   └── fetcher.py      # Apple RSS / iTunes / LRCLIB data loader
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── app.js
├── data/
│   └── tracks.db
└── requirements.txt
```

## Quick Start
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the server from the project root:
   ```bash
   uvicorn backend.app:app --reload
   ```
3. Open `http://127.0.0.1:8000` in your browser.

*(Optional) To fetch new popular songs into SQLite:*
```bash
python -m backend.fetcher
```
