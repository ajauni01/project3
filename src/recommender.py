from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
import csv

@dataclass
class Song:
    """
    Represents a song and its attributes.
    Required by tests/test_recommender.py
    """
    id: int
    title: str
    artist: str
    genre: str
    mood: str
    energy: float
    tempo_bpm: float
    valence: float
    danceability: float
    acousticness: float

@dataclass
class UserProfile:
    """
    Represents a user's taste preferences.
    Required by tests/test_recommender.py
    """
    favorite_genre: str
    favorite_mood: str
    target_energy: float
    likes_acoustic: bool


DEFAULT_WEIGHTS = {"genre": 2.0, "mood": 1.5, "energy": 1.0, "acoustic": 0.5}


def score_song(song: Song, user: UserProfile, weights: Dict = None) -> Tuple[float, List[str]]:
    """Return (score, reasons) for one song against a user profile using weighted feature matching."""
    w = {**DEFAULT_WEIGHTS, **(weights or {})}
    score = 0.0
    reasons: List[str] = []

    if song.genre == user.favorite_genre:
        score += w["genre"]
        reasons.append(f"genre match (+{w['genre']})")

    if song.mood == user.favorite_mood:
        score += w["mood"]
        reasons.append(f"mood match (+{w['mood']})")

    # Energy proximity: scales from 0 to w["energy"], falls off linearly with distance
    energy_points = round((1.0 - abs(song.energy - user.target_energy)) * w["energy"], 2)
    score += energy_points
    reasons.append(f"energy similarity (+{energy_points:.2f})")

    # Acoustic preference bonus
    if user.likes_acoustic and song.acousticness >= 0.6:
        score += w["acoustic"]
        reasons.append(f"acoustic match (+{w['acoustic']})")
    elif not user.likes_acoustic and song.acousticness < 0.4:
        score += w["acoustic"]
        reasons.append(f"non-acoustic match (+{w['acoustic']})")

    return round(score, 4), reasons


class Recommender:
    """
    OOP implementation of the recommendation logic.
    Required by tests/test_recommender.py
    """
    def __init__(self, songs: List[Song]):
        self.songs = songs

    def recommend(self, user: UserProfile, k: int = 5, weights: Dict = None) -> List[Song]:
        """Score every song with score_song, then return the top-k sorted by descending score."""
        return sorted(self.songs, key=lambda s: score_song(s, user, weights)[0], reverse=True)[:k]

    def explain_recommendation(self, user: UserProfile, song: Song) -> str:
        _, reasons = score_song(song, user)
        return "Recommended because: " + ", ".join(reasons) + "."


def load_songs(csv_path: str) -> List[Dict]:
    """Read songs.csv and return a list of dicts with numeric fields cast to float/int."""
    songs = []
    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            songs.append({
                "id":           int(row["id"]),
                "title":        row["title"],
                "artist":       row["artist"],
                "genre":        row["genre"],
                "mood":         row["mood"],
                "energy":       float(row["energy"]),
                "tempo_bpm":    float(row["tempo_bpm"]),
                "valence":      float(row["valence"]),
                "danceability": float(row["danceability"]),
                "acousticness": float(row["acousticness"]),
            })
    return songs


def recommend_songs(user_prefs: Dict, songs: List[Dict], k: int = 5, weights: Dict = None) -> List[Tuple[Dict, float, str]]:
    """Score all songs against user_prefs with score_song, then return the top-k as (song, score, explanation)."""
    profile = UserProfile(
        favorite_genre=user_prefs.get("genre", ""),
        favorite_mood=user_prefs.get("mood", ""),
        target_energy=float(user_prefs.get("energy", 0.5)),
        likes_acoustic=bool(user_prefs.get("likes_acoustic", False)),
    )

    # score_song judges each song independently, returning (score, reasons)
    scored = [
        (song_dict, *score_song(Song(**song_dict), profile, weights))
        for song_dict in songs
    ]

    # sorted() returns a new ranked list without mutating the original catalog
    ranked = sorted(scored, key=lambda x: x[1], reverse=True)

    return [
        (song_dict, score, "Recommended because: " + ", ".join(reasons) + ".")
        for song_dict, score, reasons in ranked[:k]
    ]
