"""Command line runner for the Music Recommender Simulation."""

from pathlib import Path
from recommender import load_songs, recommend_songs

DATA_PATH = Path(__file__).parent.parent / "data" / "songs.csv"

# ── User taste profile (Step 2) ───────────────────────────────────────────────
# Edit these values to change who you are recommending music for.
USER_PREFS = {
    "genre":          "pop",    # favorite genre
    "mood":           "happy",  # favorite mood
    "energy":         0.80,     # target energy  (0.0 = very calm · 1.0 = very intense)
    "likes_acoustic": False,    # True = prefers acoustic · False = prefers produced
}


def _print_recommendations(user_prefs: dict, songs: list, k: int = 5) -> None:
    """Print a formatted recommendation list for the given user profile."""
    results = recommend_songs(user_prefs, songs, k=k)

    acoustic_label = "acoustic" if user_prefs.get("likes_acoustic") else "non-acoustic"
    header = (
        f"  genre={user_prefs['genre']}  |  mood={user_prefs['mood']}"
        f"  |  energy={user_prefs['energy']:.2f}  |  {acoustic_label}"
    )

    width = 62
    print("\n" + "=" * width)
    print("  VibeFinder 1.0 — Music Recommender")
    print("=" * width)
    print(f"  Profile : {header.strip()}")
    print(f"  Catalog : {len(songs)} songs   |   Showing top {k}")
    print("=" * width)

    for rank, (song, score, explanation) in enumerate(results, start=1):
        # Strip the "Recommended because: " prefix so reasons read cleanly
        reasons = explanation.replace("Recommended because: ", "").rstrip(".")
        print(f"\n  #{rank}  {song['title']}  —  {song['artist']}")
        print(f"       Score  : {score:.2f} / 5.0")
        print(f"       Reasons: {reasons}")

    print("\n" + "=" * width + "\n")


def main() -> None:
    """Load the song catalog and print scored recommendations for USER_PREFS."""
    songs = load_songs(str(DATA_PATH))
    print(f"Loaded songs: {len(songs)}")
    _print_recommendations(USER_PREFS, songs, k=5)


if __name__ == "__main__":
    main()
