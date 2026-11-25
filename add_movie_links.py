import sqlite3

conn = sqlite3.connect("database/movies.db")
cursor = conn.cursor()

cursor.execute("PRAGMA table_info(movies)")
columns = [row[1] for row in cursor.fetchall()]

if "movie_link" not in columns:
    cursor.execute("ALTER TABLE movies ADD COLUMN movie_link TEXT")

conn.commit()
conn.close()

print("Movie link column added successfully!")