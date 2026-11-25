
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "movies.db"

poster_paths = {
    "3 Idiots": "/static/posters/3-idiots.jpg",
    "Dangal": "/static/posters/dangal.jpg",
    "RRR": "/static/posters/rrr.jpg",
    "Stree": "/static/posters/stree.jpg",
    "K.G.F: Chapter 1": "/static/posters/kgf.jpg",
}

with sqlite3.connect(DB_PATH) as con:
    for title, poster_path in poster_paths.items():
        con.execute(
            "UPDATE movies SET poster_url = ? WHERE title = ?",
            (poster_path, title),
        )

print("Movie poster paths updated!")
