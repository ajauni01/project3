"""Command line runner for the Music Recommender Simulation."""

from pathlib import Path
from recommender import load_songs, recommend_songs

DATA_PATH = Path(__file__).parent.parent / "data" / "songs.csv"

# ── Step 1: Diverse user profiles ─────────────────────────────────────────────

# Standard profiles
HIGH_ENERGY_POP = {
    "label":          "High-Energy Pop",
    "genre":          "pop",
    "mood":           "happy",
    "energy":         0.90,
    "likes_acoustic": False,
}

CHILL_LOFI = {
    "label":          "Chill Lofi",
    "genre":          "lofi",
    "mood":           "chill",
    "energy":         0.38,
    "likes_acoustic": True,
}

DEEP_INTENSE_ROCK = {
    "label":          "Deep Intense Rock",
    "genre":          "rock",
    "mood":           "intense",
    "energy":         0.95,
    "likes_acoustic": False,
}

# Adversarial / edge-case profiles — designed to probe weaknesses
CONFLICTED_HIGH_ENERGY_SAD = {
    "label":          "Adversarial: High Energy + Sad",
    # High energy and sad mood rarely coexist in the catalog — tests what happens
    # when the two strongest signals point in opposite directions.
    "genre":          "r&b",
    "mood":           "sad",
    "energy":         0.90,
    "likes_acoustic": False,
}

NO_GENRE_MATCH = {
    "label":          "Adversarial: Genre Not in Catalog (metal)",
    # No song has genre='metal', so the genre weight fires for nobody.
    # Ranking falls entirely on mood + energy — reveals how thin the fallback is.
    "genre":          "metal",
    "mood":           "intense",
    "energy":         0.88,
    "likes_acoustic": False,
}

GENRE_ENERGY_MISMATCH = {
    "label":          "Adversarial: Classical but Euphoric + High Energy",
    # Classical songs in the catalog are peaceful and low-energy.
    # A classical fan who wants euphoric high-energy music exposes
    # genre-weight dominance: the system will still surface the peaceful
    # classical song above better energy matches.
    "genre":          "classical",
    "mood":           "euphoric",
    "energy":         0.88,
    "likes_acoustic": True,
}

ALL_PROFILES = [
    HIGH_ENERGY_POP,
    CHILL_LOFI,
    DEEP_INTENSE_ROCK,
    CONFLICTED_HIGH_ENERGY_SAD,
    NO_GENRE_MATCH,
    GENRE_ENERGY_MISMATCH,
]

# ── Step 3: Experiment weights ─────────────────────────────────────────────────
# Hypothesis: doubling energy importance and halving genre importance
# will surface songs that better match the user's intensity target,
# even when a genre match exists but the energy is wrong.
EXPERIMENT_WEIGHTS = {"genre": 1.0, "mood": 1.5, "energy": 2.0, "acoustic": 0.5}
# Max score with these weights: 1.0 + 1.5 + 2.0 + 0.5 = 5.0 (same ceiling)


# ── Helpers ────────────────────────────────────────────────────────────────────

def _print_block(label: str, user_prefs: dict, songs: list,
                 k: int = 5, weights: dict = None) -> None:
    """Print a formatted recommendation block for one profile."""
    results = recommend_songs(user_prefs, songs, k=k, weights=weights)

    acoustic_label = "acoustic" if user_prefs.get("likes_acoustic") else "non-acoustic"
    width = 66

    print("\n" + "=" * width)
    print(f"  {label}")
    print("=" * width)
    print(f"  genre={user_prefs['genre']}  |  mood={user_prefs['mood']}"
          f"  |  energy={user_prefs['energy']:.2f}  |  {acoustic_label}")
    if weights:
        w_str = "  ".join(f"{k}={v}" for k, v in weights.items())
        print(f"  [EXPERIMENT weights]  {w_str}")
    print("-" * width)

    for rank, (song, score, explanation) in enumerate(results, start=1):
        reasons = explanation.replace("Recommended because: ", "").rstrip(".")
        print(f"  #{rank}  {song['title']}  —  {song['artist']}")
        print(f"       Score  : {score:.2f} / 5.0")
        print(f"       Reasons: {reasons}")

    print("=" * width)


def main() -> None:
    """Run all profiles and the experiment, printing results to the terminal."""
    songs = load_songs(str(DATA_PATH))
    print(f"Loaded songs: {len(songs)}\n")

    # ── Step 1 & 2: All profiles with default weights ──────────────────────────
    print("━" * 66)
    print("  STEP 1 — Stress Test: All Profiles (default weights)")
    print("━" * 66)
    for profile in ALL_PROFILES:
        label = profile.pop("label")
        _print_block(label, profile, songs)
        profile["label"] = label          # restore so profile dict stays intact

    # ── Step 3: Experiment — energy×2, genre×0.5 ──────────────────────────────
    print("\n" + "━" * 66)
    print("  STEP 3 — Experiment: energy×2 / genre×0.5")
    print("  Comparing High-Energy Pop with default vs. shifted weights")
    print("━" * 66)

    pop = HIGH_ENERGY_POP
    _print_block("High-Energy Pop  [DEFAULT weights]", pop, songs)
    _print_block("High-Energy Pop  [EXPERIMENT weights]", pop, songs,
                 weights=EXPERIMENT_WEIGHTS)


if __name__ == "__main__":
    main()
