import mysql.connector
import os
from dotenv import load_dotenv

load_dotenv()
USER=os.getenv("DB_USER")
PASSWORD=os.getenv("DB_PASSWORD")
HOST=os.getenv("DB_HOST")
DB=os.getenv("DB_NAME")

DB_CONFIG = {
    "host": HOST,
    "user": USER,
    "password": PASSWORD,
    "database": DB,
}

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)


def init_db() -> None:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS tracks (
            id INT AUTO_INCREMENT PRIMARY KEY,
            mbid VARCHAR(64) UNIQUE,
            title VARCHAR(255) NOT NULL,
            artist VARCHAR(255) NOT NULL,
            release_year VARCHAR(10) DEFAULT '',
            tags TEXT,
            lyrics MEDIUMTEXT NOT NULL,
            preview VARCHAR(500) DEFAULT '',
            artwork VARCHAR(500) DEFAULT '',
            valence FLOAT NOT NULL,
            energy FLOAT DEFAULT NULL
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
    return {f"{artist.lower()}::{title.lower()}" for artist, title in rows}


def insert_track(
    mbid: str,
    title: str,
    artist: str,
    release_year: str,
    tags: str,
    lyrics: str,
    valence: float,
    preview: str = "",
    artwork: str = "",
    energy: float | None = None,
) -> bool:
    """Inserts a track and returns True if added, False if it already existed."""
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        """
        INSERT IGNORE INTO tracks
            (mbid, title, artist, release_year, tags, lyrics, valence, preview, artwork, energy)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (mbid, title, artist, release_year, tags, lyrics, valence, preview, artwork, energy),
    )
    added = cur.rowcount > 0
    conn.commit()
    cur.close()
    conn.close()
    return added


def get_all_tracks() -> list[dict]:
    conn = get_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM tracks ORDER BY id ASC")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows


if __name__ == "__main__":
    init_db()
    print(f"Initialized table 'tracks' in {DB_CONFIG['database']}")
