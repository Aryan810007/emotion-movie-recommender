import sqlite3

conn = sqlite3.connect("database/movies.db")
cursor = conn.cursor()

movie_links = {
    "3 Idiots": "https://www.youtube.com/results?search_query=3+Idiots+trailer",
    "Dangal": "https://www.youtube.com/results?search_query=Dangal+trailer",
    "PK": "https://www.youtube.com/results?search_query=PK+trailer",
    "Taare Zameen Par": "https://www.youtube.com/results?search_query=Taare+Zameen+Par+trailer",
    "Stree":"https://www.youtube.com/results?search_query=stree",
}

for title, link in movie_links.items():
    cursor.execute(
        "UPDATE movies SET movie_link = ? WHERE title = ?",
        (link, title) 
    )

conn.commit()
print("Movie links updated:", cursor.rowcount)
conn.close()
