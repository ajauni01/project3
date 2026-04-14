# Model Card: Music Recommender Simulation

## 1. Model Name

**VibeFinder 1.0**

---

## 2. Intended Use

This system suggests up to 5 songs from a 10-song catalog that best match a user's stated preferences for genre, mood, energy, and acoustic character. It is designed for classroom exploration of how recommender systems turn structured data into ranked suggestions — not for deployment with real users. It assumes the user can articulate their preferences in advance and that a small, hand-curated catalog is an acceptable stand-in for a real music library.

---

## 3. How the Model Works

When you tell the system your favorite genre, preferred mood, target energy level, and whether you like acoustic music, it goes through every song in the catalog and gives each one a "match score." The score rewards four things:

1. **Genre match** — the biggest reward, because genre is the clearest statement of taste
2. **Mood match** — the second biggest reward, capturing the emotional tone you want
3. **Energy closeness** — a sliding reward that is highest when a song's energy level is almost identical to yours and shrinks as the gap widens
4. **Acoustic fit** — a small bonus when the song's acoustic character matches your preference

Once every song has a score, the system sorts them from highest to lowest and hands you the top five. It also writes a short sentence explaining why each song was chosen.

---

## 4. Data

The catalog is `data/songs.csv`, containing **10 songs** across 7 genres:

| Genre | Songs |
|---|---|
| lofi | 3 (Midnight Coding, Library Rain, Focus Flow) |
| pop | 2 (Sunrise City, Gym Hero) |
| indie pop | 1 (Rooftop Lights) |
| rock | 1 (Storm Runner) |
| ambient | 1 (Spacewalk Thoughts) |
| jazz | 1 (Coffee Shop Stories) |
| synthwave | 1 (Night Drive Loop) |

No songs were added or removed from the starter dataset. The catalog is heavily weighted toward low-energy and electronic genres. Hip-hop, R&B, classical, country, and non-English music are entirely absent. The moods represented (happy, chill, intense, focused, relaxed, moody) reflect a fairly narrow emotional spectrum skewed toward calm or upbeat Western listening contexts. The data mostly reflects the taste of someone familiar with indie/electronic scenes.

---

## 5. Strengths

- **Clear taste profiles are served well.** Users who have a strong genre and mood preference (e.g., lofi/chill or rock/intense) receive highly relevant top results — the genre and mood weights together cover most of the maximum possible score.
- **Transparent scoring.** Every recommendation comes with a plain-language explanation. There is no black-box component; the score formula is readable and auditable.
- **Handles energy proximity gracefully.** The linear falloff means a small energy mismatch incurs only a small penalty, so the system does not harshly penalize songs that are close but not perfect.
- **Acoustic preference acts as a useful tiebreaker.** When two songs are otherwise tied, whether they are acoustic or produced often correctly differentiates them for the user.

---

## 6. Limitations and Bias

- **Genre dominance can produce counterintuitive results.** A high-energy user who lists "lofi" as their favorite genre will receive low-energy lofi songs above high-energy songs in other genres, because the genre bonus (2.0) outweighs the maximum energy penalty (1.0).
- **No diversity enforcement.** A lofi user's top 3 results are all lofi songs. A real playlist needs variation to remain engaging.
- **Catalog bias toward Western, English-language genres.** Any user whose taste sits outside the represented genres receives no genre bonus at all. Their recommendations are shaped entirely by mood and energy, which feels generic.
- **Underrepresented moods.** There is no "sad," "angry," "romantic," or "nostalgic" song. Users seeking those moods will get poor mood matches.
- **Binary acoustic flag is too coarse.** A user who prefers acoustic folk but tolerates lightly produced indie music cannot express that nuance.
- **Valence and danceability are ignored.** These features are loaded but never used. A high-valence user and a low-valence user receive identical recommendations if their other preferences match.
- **Potential unfairness at scale.** If this system were used in a real product, genres with few songs would be systematically under-recommended. Artists in underrepresented genres would receive less exposure — a feedback loop that could make the catalog more homogeneous over time.

---

## 7. Evaluation

Three user profiles were tested manually:

**Profile 1 — Pop / happy / high energy (0.8)**
- Top result: Sunrise City (score 4.98). Matched on genre, mood, energy, and acoustic preference — exactly the song a human curator would pick. Results 2-3 shared the genre but missed mood, which felt right.

**Profile 2 — Lofi / chill / acoustic / low energy (0.38)**
- Top results: Library Rain (4.97) and Midnight Coding (4.96). The two lofi/chill songs were near-tied because their energy values (0.35 and 0.42) are almost equidistant from the target (0.38). This showed the scoring is sensitive and precise at the top.

**Profile 3 — Rock / intense / very high energy (0.9)**
- Top result: Storm Runner (4.99) — the only rock song, a near-perfect match. Rank 2 onward fell to mood-only matches (Gym Hero, a pop/intense song). This exposed how quickly the catalog runs dry for niche genres.

**Edge case — Genre not in catalog (country)**
- No genre bonus fired. The top result was the song with the closest mood and energy. Results were plausible but felt generic, confirming that catalog coverage is the system's main ceiling.

The two automated tests (`test_recommend_returns_songs_sorted_by_score`, `test_explain_recommendation_returns_non_empty_string`) both pass, verifying that the ranking rule correctly orders songs and that explanations are always non-empty.

---

## 8. Future Work

- **Expand and diversify the catalog.** Adding 50+ songs across more genres (hip-hop, R&B, classical, Latin) would make the system useful for a broader range of users and reduce the genre-gap problem.
- **Add a diversity step to the ranker.** After scoring, apply a penalty for consecutive songs from the same genre or artist to produce more varied playlists.
- **Use valence and danceability.** These already exist in the data. A valence weight would help distinguish songs that are sonically similar but emotionally different (e.g., a moody synthwave track vs. a cheerful pop track with similar energy).
- **Continuous acoustic preference.** Replace the boolean `likes_acoustic` with a float `target_acousticness` so users can express degrees of preference.
- **Listening history.** Track which songs a user has heard and downrank recently played songs to improve novelty.
- **Group recommendations.** Accept multiple user profiles and score songs on how well they satisfy all users simultaneously — useful for shared listening contexts like parties or road trips.

---

## 9. Personal Reflection

The most surprising thing was how much the catalog shapes the output before the algorithm even runs. No matter how carefully the scoring weights are tuned, a user who likes country music will never get a satisfying recommendation because the data simply does not contain that world. This made concrete something that is easy to miss when reading about recommender systems in theory: the data is not neutral. Whoever chose these 10 songs made implicit decisions about whose taste matters, and those decisions ripple through every recommendation the system produces.

Building the scoring rule also made the tradeoffs visible in a way that using Spotify never does. Every weight is a claim about what matters most to listeners in general — and that claim might be wrong for any specific person. Real recommender systems learn those weights from millions of listening events, which is more accurate but also means they are optimizing for the average user, potentially at the expense of users with unusual or niche tastes. Human judgment still matters in deciding what to measure, what to weight, and whose listening behavior counts as signal.
