
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "movies.db"

with sqlite3.connect(DB_PATH) as con:
    rows = con.execute(
        "SELECT title, poster_url FROM movies"
    ).fetchall()

for title, poster_url in rows:
    print(f"{title}: {poster_url}")
