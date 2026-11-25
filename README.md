# Emotion Movie Recommender

A beginner-friendly Flask starter project that detects facial emotion from a webcam using a CNN and recommends movies.

## Setup (Mac)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python app.py
```

Open http://127.0.0.1:5000

## Train the emotion model

1. Download the FER-2013 CSV dataset (for example, from Kaggle) and put it at `data/fer2013.csv`.
2. Open `train_model.ipynb` in VS Code (install the Python and Jupyter extensions if prompted).
3. Select the `.venv` Python kernel and run cells in order.
4. The notebook saves `models/emotion_model.keras`.

The app intentionally reports a helpful message until the trained model exists. It does not fabricate predictions.

## Dataset format

The notebook expects FER-2013 CSV columns `emotion`, `pixels`, and `Usage`; pixels should be 2304 space-separated values for a 48x48 grayscale image.

## Movie recommendations

A small sample movie catalog is seeded into SQLite on startup. Recommendations currently use a transparent emotion-to-genre baseline. Add your own movie rows or integrate TMDB using a valid API key. Facial expressions are not guaranteed to represent a person's actual mood; provide user choice and avoid storing webcam images.
