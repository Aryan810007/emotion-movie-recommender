import os
import sqlite3
import random
from pathlib import Path

import tensorflow as tf
import numpy as np
import cv2


import numpy as np
from flask import Flask, jsonify, render_template, request
from dotenv import load_dotenv

try:
    from tensorflow.keras.models import load_model
except Exception:
    load_model = None

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")
app = Flask(__name__)
DB_PATH = BASE_DIR / "database" / "movies.db"
MODEL_PATH = BASE_DIR / "models" / "emotion_model.keras"
# EMOTIONS = ["Angry", "Disgust", "Fear", "Happy", "Sad", "Surprise", "Neutral"]
EMOTIONS = [
    "Angry",
    "Disgust",
    "Fear",
    "Happy",
    "Neutral",
    "Sad",
    "Surprise"
]

emotion_model = tf.keras.models.load_model(MODEL_PATH)

print("Emotion model loaded successfully!")

# emotion_model = None

def predict_emotion(image):
    # Convert image to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    # Resize image to 48x48
    resized = cv2.resize(gray, (48, 48))

    # Normalize image
    normalized = resized.astype("float32") / 255.0

    # Prepare image for CNN
    input_image = np.expand_dims(normalized, axis=0)
    input_image = np.expand_dims(input_image, axis=-1)

    # Predict emotion
    predictions = emotion_model.predict(input_image, verbose=0)

    predicted_index = int(np.argmax(predictions))
    emotion = EMOTIONS[predicted_index]
    confidence = float(predictions[0][predicted_index]) * 100

    return emotion, round(confidence, 2)



def get_model():
    global emotion_model
    if emotion_model is None and load_model and MODEL_PATH.exists():
        emotion_model = load_model(MODEL_PATH)
    return emotion_model


def init_db():
    DB_PATH.parent.mkdir(exist_ok=True)

    with sqlite3.connect(DB_PATH) as con:

        # Create movies table
        con.execute("""
            CREATE TABLE IF NOT EXISTS movies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                genres TEXT NOT NULL DEFAULT '',
                overview TEXT NOT NULL DEFAULT '',
                poster_url TEXT NOT NULL DEFAULT '',
                tmdb_id INTEGER,
                movie_link TEXT NOT NULL DEFAULT ''
            )
        """)

        # Check existing database columns
        columns = [
            row[1]
            for row in con.execute("PRAGMA table_info(movies)").fetchall()
        ]

        # Add movie_link if it does not exist
        if "movie_link" not in columns:
            con.execute("""
                ALTER TABLE movies
                ADD COLUMN movie_link TEXT NOT NULL DEFAULT ''
            """)

        # Add sample movies only if database is empty
        count = con.execute(
            "SELECT COUNT(*) FROM movies"
        ).fetchone()[0]

        if count == 0:
            samples = [
                ("The Intouchables", "Comedy|Drama",
                 "An uplifting friendship story.", ""),
                ("Paddington 2", "Comedy|Family",
                 "A warm, funny family adventure.", ""),
                ("The Martian", "Adventure|Sci-Fi",
                 "An astronaut fights to survive on Mars.", ""),
                ("Inside Out", "Animation|Comedy|Family",
                 "Emotions guide a young girl's life.", ""),
                ("The Dark Knight", "Action|Crime|Drama",
                 "A hero faces a chaotic criminal.", ""),
                ("The Grand Budapest Hotel", "Comedy|Adventure",
                 "A whimsical hotel adventure.", ""),
                ("Interstellar", "Adventure|Drama|Sci-Fi",
                 "A journey across space and time.", ""),
                ("Finding Nemo", "Animation|Adventure|Family",
                 "A father searches the ocean for his son.", ""),
                ("Knives Out", "Mystery|Comedy|Crime",
                 "A detective investigates a family mystery.", ""),
                ("The Pursuit of Happyness", "Drama",
                 "A father perseveres through hardship.", "")
            ]

            con.executemany("""
                INSERT INTO movies
                (title, genres, overview, poster_url)
                VALUES (?, ?, ?, ?)
            """, samples)

    print("Database initialized successfully!")



def recommend_movies(emotion, limit=6):

    mapping = {
        "Happy": ["Comedy", "Adventure", "Family"],
        "Sad": ["Comedy", "Family", "Drama"],
        "Angry": ["Action", "Adventure", "Thriller"],
        "Fear": ["Comedy", "Family", "Animation"],
        "Disgust": ["Comedy", "Family", "Drama"],
        "Surprise": ["Mystery", "Sci-Fi", "Adventure"],
        "Neutral": ["Drama", "Documentary", "Sci-Fi"],
    }

    genres = mapping.get(emotion, mapping["Neutral"])

    with sqlite3.connect(DB_PATH) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute("SELECT * FROM movies").fetchall()

    matching_movies = []

    for row in rows:
        movie = dict(row)
        movie_genres = movie["genres"].split("|")

        score = sum(genre in movie_genres for genre in genres)

        if score > 0:
            matching_movies.append((score, movie))

    # Randomize movies with equal relevance scores
    random.shuffle(matching_movies)
    matching_movies.sort(key=lambda item: item[0], reverse=True)

    # Select a random group from the matching movies
    selected = matching_movies[:min(len(matching_movies), 20)]

    if selected:
        selected_movies = random.sample(
            selected,
            min(limit, len(selected))
        )
        return [movie for score, movie in selected_movies]

    # If no matching genre exists, show random movies
    all_movies = [dict(row) for row in rows]
    return random.sample(all_movies, min(limit, len(all_movies)))



# def recommend_movies(emotion, limit=6):
#     # Simple, transparent baseline mapping. Can later be replaced by a learned recommender.
#     mapping = {
#         "Happy": ["Comedy", "Adventure", "Family"],
#         "Sad": ["Comedy", "Family", "Drama"],
#         "Angry": ["Action", "Adventure", "Thriller"],
#         "Fear": ["Comedy", "Family", "Animation"],
#         "Disgust": ["Comedy", "Family", "Drama"],
#         "Surprise": ["Mystery", "Sci-Fi", "Adventure"],
#         "Neutral": ["Drama", "Documentary", "Sci-Fi"],
#     }
#     genres = mapping.get(emotion, mapping["Neutral"])
#     with sqlite3.connect(DB_PATH) as con:
#         con.row_factory = sqlite3.Row
#         rows = con.execute("SELECT * FROM movies").fetchall()
#     scored = []
#     for row in rows:
#         movie_genres = row["genres"].split("|")
#         score = sum(g in movie_genres for g in genres)
#         scored.append((score, dict(row)))
#     scored.sort(key=lambda x: (-x[0], x[1]["title"]))
#     return [m for score, m in scored[:limit] if score > 0] or [m for _, m in scored[:limit]]

@app.route("/")
def index():
    return render_template("index.html", tmdb_configured=bool(os.getenv("TMDB_API_KEY")))

@app.route("/api/predict", methods=["POST"])
def predict():
    payload = request.get_json(silent=True) or {}
    image = payload.get("image", "")
    if not image.startswith("data:image/"):
        return jsonify(error="Please send a webcam image."), 400
    model = get_model()
    if model is None:
        return jsonify(error="Trained model not found. Train the model in train_model.ipynb and save it as models/emotion_model.keras."), 503
    try:
        import base64
        from io import BytesIO
        from PIL import Image
        encoded = image.split(",", 1)[1]
        img = Image.open(BytesIO(base64.b64decode(encoded))).convert("L").resize((48, 48))
        arr = np.asarray(img, dtype=np.float32) / 255.0
        arr = arr.reshape(1, 48, 48, 1)
        prediction = model.predict(arr, verbose=0)[0]
        idx = int(np.argmax(prediction))
        emotion = EMOTIONS[idx]
        confidence = float(prediction[idx])
        movies = recommend_movies(emotion)
        return jsonify(emotion=emotion, confidence=round(confidence * 100, 1), movies=movies)
    except Exception as exc:
        return jsonify(error=f"Prediction failed: {exc}"), 500

@app.route("/api/movies")
def movies_api():
    emotion = request.args.get("emotion", "Neutral")
    return jsonify(emotion=emotion, movies=recommend_movies(emotion))

# if __name__ == "__main__":
#     init_db()
#     app.run(debug=True)

# if __name__ == "__main__":
#     app.run(debug=True, port=5001)

if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5001)

