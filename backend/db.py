import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "tracks.db"


def get_connection() -> sqlite3.Connection:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS tracks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            artist TEXT NOT NULL,
            release_year TEXT DEFAULT '',
            tags TEXT DEFAULT '',
            lyrics TEXT NOT NULL,
            preview TEXT DEFAULT '',
            artwork TEXT DEFAULT '',
            valence REAL NOT NULL,
            UNIQUE(artist, title)
        )
        """
    )
    conn.commit()
    cur.close()
    conn.close()


def get_existing_slugs() -> set[str]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT artist, title FROM tracks")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return {f"{row['artist'].lower()}::{row['title'].lower()}" for row in rows}


def insert_track(
    title: str,
    artist: str,
    release_year: str,
    tags: str,
    lyrics: str,
    valence: float,
    preview: str = "",
    artwork: str = "",
) -> bool:
    """Inserts a track and returns True if added, False if it already existed."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT OR IGNORE INTO tracks
            (title, artist, release_year, tags, lyrics, valence, preview, artwork)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (title, artist, release_year, tags, lyrics, valence, preview, artwork),
    )
    added = cur.rowcount > 0
    conn.commit()
    cur.close()
    conn.close()
    return added


def get_all_tracks() -> list[dict]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM tracks ORDER BY id ASC")
    rows = [dict(row) for row in cur.fetchall()]
    cur.close()
    conn.close()
    return rows


def get_track_lyrics(track_id: int) -> str | None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT lyrics FROM tracks WHERE id = ?", (track_id,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row["lyrics"] if row else None


if __name__ == "__main__":
    init_db()
    print(f"Initialized table 'tracks' in {DB_PATH}")