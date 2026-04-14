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

The catalog is `data/songs.csv`, containing **18 songs** across 11 genres:

| Genre | Count | Songs |
|---|---|---|
| lofi | 3 | Midnight Coding, Library Rain, Focus Flow |
| pop | 2 | Sunrise City, Gym Hero |
| hip-hop | 2 | Block Party Anthem, Zone In |
| r&b | 2 | Golden Hour Kiss, Empty Glass |
| indie pop | 1 | Rooftop Lights |
| rock | 1 | Storm Runner |
| ambient | 1 | Spacewalk Thoughts |
| jazz | 1 | Coffee Shop Stories |
| synthwave | 1 | Night Drive Loop |
| classical | 1 | Morning Prelude |
| country | 1 | Old Dirt Road |
| folk | 1 | Porch Light Lullaby |
| electronic | 1 | Neon Overflow |

8 songs were added to the original 10 to improve genre and mood coverage. Despite expansion, several genres (metal, latin, reggae, K-pop) remain absent, and any user whose favorite genre is missing receives zero genre bonus. The catalog still skews toward Western English-language music and does not represent non-English moods or naming conventions.

---

## 5. Strengths

- **Clear taste profiles are served well.** Users who have a strong genre and mood preference (e.g., lofi/chill or rock/intense) receive highly relevant top results — the genre and mood weights together cover most of the maximum possible score.
- **Transparent scoring.** Every recommendation comes with a plain-language explanation. There is no black-box component; the score formula is readable and auditable.
- **Handles energy proximity gracefully.** The linear falloff means a small energy mismatch incurs only a small penalty, so the system does not harshly penalize songs that are close but not perfect.
- **Acoustic preference acts as a useful tiebreaker.** When two songs are otherwise tied, whether they are acoustic or produced often correctly differentiates them for the user.

---

## 6. Limitations and Bias

- **Genre weight dominates and can override every other signal.** During stress testing, a user who asked for "classical, euphoric, high-energy (0.88)" received Morning Prelude — a calm, peaceful song — as their top result (score 2.84) over Neon Overflow, which actually matched their euphoric mood and energy target (score 2.43). The genre string match (+2.0) outweighed a 0.66-point energy penalty and a missing mood bonus. This is the clearest discovered bias: the system over-prioritizes genre identity over how a song actually sounds.

- **Conflicting preferences produce low-confidence recommendations.** When a user asked for "r&b, sad, energy 0.90," the top result was Empty Glass (score 4.01) — correct genre and mood, but with energy only 0.41. The system still ranked it first because genre + mood (+3.5) dwarfed the energy mismatch penalty. The recommendation is technically right by the formula but wrong by intuition: a "sad, high-energy r&b" song does not exist in the catalog, and the system has no way to flag that it is making a low-confidence guess.

- **No genre in catalog means no confident ranking.** A metal user gets no genre bonus for any song. The highest score achieved was 2.97 (Storm Runner, mood + energy match) — barely above what any song can reach without a genre hit. The system produces a ranked list but cannot communicate that it is operating outside its useful range.

- **No diversity enforcement.** All top-3 results for lofi and rock users are from the same genre. A real playlist would mix genres to maintain listener interest.

- **Valence and danceability are ignored.** These loaded features go unused. Two songs with identical genre, mood, and energy but opposite emotional valence (one uplifting, one dark) receive the same score.

---

## 7. Evaluation

Six profiles were tested, including three adversarial cases designed to expose weaknesses.

**Profile 1 — High-Energy Pop (pop / happy / 0.90)**
- Top result: Sunrise City (4.92). Matched on all four signals. This felt correct — it is exactly what a human curator would pick. Gym Hero ranked second despite missing the mood match, because the pop genre bonus kept it high.

**Profile 2 — Chill Lofi (lofi / chill / 0.38 / acoustic)**
- Top two: Library Rain (4.97) and Midnight Coding (4.96), separated by 0.01 points. Both are lofi/chill — the tiny gap is due to energy proximity alone (0.35 vs 0.42 against target 0.38). This showed the formula is precise but produces a near-identical cluster at the top.

**Profile 3 — Deep Intense Rock (rock / intense / 0.95)**
- Top result: Storm Runner (4.96). The only rock song in the catalog. Rank 2 (Gym Hero, 2.98) dropped by almost 2 full points because it has no genre match — confirming that genre weight is the single biggest score driver.

**Adversarial 1 — High Energy + Sad (r&b / sad / 0.90)**
- Surprising result: Empty Glass scored 4.01 despite having energy 0.41, far below the user's 0.90 target. Genre + mood bonuses (3.5 points) were so large they masked a 0.49-point energy mismatch. The system recommended a slow, sad song to someone who wanted high-energy — technically correct by the formula, wrong by intuition.

**Adversarial 2 — Genre Not in Catalog (metal / intense / 0.88)**
- Highest score achieved: 2.97 (Storm Runner, mood + energy only). The entire top-5 scored below 3.0 — well below what a genre match would provide. The system produces a list but has no way to signal that it is operating outside its competence.

**Adversarial 3 — Classical but Euphoric + High Energy (classical / euphoric / 0.88)**
- Morning Prelude ranked #1 (2.84) despite terrible energy and mood alignment, because the genre string matched. Neon Overflow — which matched both mood (euphoric) and energy (0.95) — ranked second at 2.43. This is the clearest demonstration of the genre-dominance bias.

**Step 3 Experiment — energy×2 / genre×0.5 on High-Energy Pop**
- With shifted weights, Rooftop Lights jumped from #3 to #2 (displacing Gym Hero), and Storm Runner moved from score 1.49 to 2.48. Songs that more closely matched the energy target gained ground. The #1 result (Sunrise City) did not change because it matched on every signal — but the relative ordering of songs that missed mood or genre shifted noticeably. The experiment showed that the current genre weight is high enough to sometimes overshadow real energy preferences.

Both automated tests pass at every stage.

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
