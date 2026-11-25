
import csv
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
CSV_PATH = BASE_DIR / "data" / "indian_movies.csv"
DB_PATH = BASE_DIR / "database" / "movies.db"

# Check that the CSV file exists
if not CSV_PATH.exists():
    print("Error: indian_movies.csv was not found in the data folder.")
    raise SystemExit(1)

# Read movies from CSV
with open(CSV_PATH, encoding="utf-8", newline="") as file:
    movies = list(csv.DictReader(file))

# Connect to the existing SQLite database
with sqlite3.connect(DB_PATH) as con:
    con.row_factory = sqlite3.Row

    # Get movie titles already in the database
    existing_titles = {
        row["title"].strip().lower()
        for row in con.execute("SELECT title FROM movies")
    }

    added = 0

    for movie in movies:
        title = movie["title"].strip()

        # Skip movies that are already in the database
        if title.lower() in existing_titles:
            continue

        con.execute(
            """
            INSERT INTO movies (title, genres, overview, poster_url)
            VALUES (?, ?, ?, ?)
            """,
            (
                title,
                movie["genres"].strip(),
                movie["overview"].strip(),
                movie["poster_url"].strip(),
            ),
        )

        existing_titles.add(title.lower())
        added += 1

print(f"Import complete! Added {added} new movies.")
