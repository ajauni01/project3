# Model Card: Music Recommender Simulation

---

## 1. Model Name

**VibeFinder 1.0**

---

## 2. Goal / Task

VibeFinder tries to predict which songs from a small catalog a user would most enjoy, based on four things they tell it upfront: their favorite genre, their preferred mood, how energetic they want the music to feel, and whether they like acoustic or produced sound.

It does not learn over time. It does not watch what you skip or replay. Every session starts fresh from the same four inputs and the same 18 songs. The goal is to take simple structured data and turn it into a ranked list of suggestions — and to make the reasoning behind each suggestion visible and understandable.

---

## 3. Data Used

**Dataset:** `data/songs.csv` — 18 songs, hand-curated.

**Features stored for each song:**

| Feature | What it means |
|---|---|
| `genre` | Musical category (pop, lofi, rock, r&b, etc.) |
| `mood` | Emotional tone (happy, chill, intense, sad, etc.) |
| `energy` | How intense or calm the song feels (0.0 – 1.0) |
| `acousticness` | How acoustic vs. produced the song sounds (0.0 – 1.0) |
| `tempo_bpm` | Beats per minute |
| `valence` | How positive or negative the song sounds (0.0 – 1.0) |
| `danceability` | How easy it is to dance to (0.0 – 1.0) |

**Genres represented:** lofi (3), pop (2), hip-hop (2), r&b (2), rock (1), ambient (1), jazz (1), synthwave (1), indie pop (1), classical (1), country (1), folk (1), electronic (1).

**Limits of the data:**
- Only 18 songs total — too small to serve users with niche tastes.
- Many genres are entirely missing: metal, latin, reggae, K-pop, gospel, and more.
- All songs are Western and English-language.
- `valence` and `danceability` are stored but never used by the scoring rule.
- The catalog reflects the taste of whoever built it — it is not neutral.

---

## 4. Algorithm Summary

Here is how the system decides which songs to suggest, in plain language:

For every song in the catalog, the system calculates a **match score** between 0 and 5. It adds up four parts:

1. **Genre bonus (+2.0 points)** — If the song's genre matches your favorite genre exactly, it gets 2 full points. This is the biggest single reward.

2. **Mood bonus (+1.5 points)** — If the song's mood matches your preferred mood exactly, it gets 1.5 points.

3. **Energy closeness (0 to +1.0 points)** — The system measures the gap between the song's energy level and your target energy. A perfect match gives the full point. The further apart they are, the smaller the reward. A song that is 0.5 away from your target gets only 0.5 points for energy.

4. **Acoustic preference (+0.5 points)** — A small bonus if the song's acoustic character lines up with your preference (acoustic or produced).

Once every song has a score, the system sorts the list from highest to lowest and returns the top five. Every song also comes with a short explanation listing which parts fired and how many points each one added.

**Example:** A user who wants pop / happy / high energy (0.90) / non-acoustic would see Sunrise City score 4.92 — genre hit (+2.0), mood hit (+1.5), energy very close (+0.92), acoustic preference met (+0.5).

---

## 5. Observed Behavior / Biases

**Genre almost always wins, even when it should not.**

The genre bonus (2.0 points) is so large that a song with the right genre label will beat a song that actually fits the mood and energy better. This was discovered by testing a user who asked for "classical, euphoric, high energy (0.88)." The system returned Morning Prelude — a quiet, peaceful piano piece — as the #1 result (score 2.84), ahead of Neon Overflow (an electronic track that matched the euphoric mood and 0.88 energy target, score 2.43). Morning Prelude won only because the word "classical" matched. Everything else about the song was wrong for what the user described.

**The system sounds confident even when its guess is weak.**

When a metal fan used the system, no genre bonus fired for any song. The top result still got a score of 2.97 and came with a confident explanation. There is no warning that the system has run out of relevant songs. A score of 2.97 looks meaningful, but it just means "best we could do with no matching genre."

**Conflicting preferences are silently ignored.**

A user who wanted "r&b, sad, but high energy (0.90)" got Empty Glass as their #1 pick — correct genre and mood, but the song's actual energy is 0.41. The genre + mood bonuses together (3.5 points) were large enough to hide the energy mismatch. The system had no mechanism to say "these preferences conflict" or "I found your genre and mood but the energy is very different from what you asked for."

---

## 6. Evaluation Process

Six user profiles were tested — three reasonable and three adversarial (designed to break things).

**Reasonable profiles:**
- **High-Energy Pop (pop / happy / 0.90):** Sunrise City was #1 with 4.92. All four signals matched. This felt exactly right.
- **Chill Lofi (lofi / chill / 0.38 / acoustic):** Library Rain and Midnight Coding were nearly tied at 4.97 and 4.96. Both lofi/chill songs are so similar that only a 0.01 energy difference separated them at the top.
- **Deep Intense Rock (rock / intense / 0.95):** Storm Runner was a clear #1 at 4.96. After that, scores fell below 3.0 because the catalog only has one rock song.

**Adversarial profiles:**
- **High Energy + Sad:** Empty Glass (energy 0.41) ranked #1 for a user who wanted energy 0.90. Genre + mood points masked the energy contradiction.
- **No genre match (metal):** Best score was 2.97. The entire top-5 was below 3.0 — the system never flagged that it had no suitable songs.
- **Classical but Euphoric + High Energy:** Genre dominance bias clearly exposed. Peaceful piano ranked above an actually euphoric electronic track.

**Weight experiment (Step 3):** Doubled the energy weight to 2.0 and halved the genre weight to 1.0. With the new weights, Rooftop Lights jumped from #3 to #2 for the pop profile (better mood + energy alignment), and Storm Runner's score nearly doubled (1.49 → 2.48). The experiment confirmed that the default genre weight can overshadow genuine energy preferences.

**Automated tests:** Both tests pass at every stage — recommendations are correctly sorted by score, and explanations are always non-empty strings.

---

## 7. Intended Use and Non-Intended Use

**What this system is designed for:**
- Classroom exploration of how a recommender system works.
- Learning how scoring weights shape recommendations and where they can go wrong.
- Demonstrating the difference between a per-song scoring rule and a list-level ranking rule.
- Showing how bias can enter a system through data choices, not just algorithm choices.

**What this system should NOT be used for:**
- Recommending music to real users in a real product. The catalog is too small and the scoring is too simple to produce results people would actually trust.
- Making decisions about which artists or genres get promoted. The system has no awareness of fairness, representation, or commercial impact.
- Any context where a confident-sounding wrong answer has real consequences. VibeFinder can be confidently wrong — it gives a score and an explanation even when it has no good answer.
- Replacing human curation. A human music curator would notice when a "calm classical song" is a wrong recommendation for someone who asked for "high-energy euphoria." This system cannot.

---

## 8. Ideas for Improvement

**1. Add a confidence signal to the score.**
If the best-matching song scores below 3.0, the system should tell the user: "I didn't find a strong match for your preferences — here are the closest options, but they may not feel right." Right now it presents a 2.97 score with the same confidence as a 4.92 score.

**2. Reduce genre weight and use valence.**
Halving the genre weight to 1.0 and adding a valence component (e.g., +0.75 if `|song.valence - user.target_valence| < 0.2`) would let the system distinguish between a dark synthwave track and a cheerful pop track with identical energy levels. The weight experiment already showed that lowering genre weight makes rankings more intuitive for users whose energy target matters most.

**3. Add a diversity pass to the ranking step.**
After scoring, apply a small penalty to any song that shares a genre with an already-selected result. This would break up the lofi-cluster problem (all top-3 results being lofi songs for a lofi user) and produce more varied playlists without touching the scoring logic.

---

## 9. Personal Reflection

**Biggest learning moment:**
The most important thing I learned is that the data shapes the recommendations before the algorithm even runs. No matter how carefully the scoring weights are tuned, a user who likes metal will never get a good recommendation because the data does not contain that world. This sounds obvious, but it only became real when I watched a metal user get a confident, formatted list of songs — none of which were actually metal. The system did not fail because the math was wrong. It failed because whoever built the catalog made a choice about whose taste counts.

**How AI tools helped — and when I needed to double-check:**
AI tools were useful for generating the initial scoring formula, suggesting adversarial test profiles, and drafting plain-language explanations. But I had to check the actual numbers every time. The AI would describe a behavior ("genre dominance can produce counterintuitive results") that sounded correct, but I needed to run the code and look at real scores to know whether the description was accurate. In one case, the generated explanation said the energy weight was "small" — but the energy component can contribute up to 2.0 points in the experiment configuration, which is not small at all. Reading the output critically and comparing it to what the code actually does was more important than trusting any generated description.

**What surprised me about how simple algorithms can "feel" like recommendations:**
I expected a formula this simple to produce obviously mechanical results. What surprised me was how often it produced recommendations that felt genuinely right. Sunrise City for a pop/happy/high-energy user, Library Rain for a chill/acoustic/lofi user — these results are exactly what a human would pick. The formula is four weighted additions, and it captures real musical intuition most of the time. The surprise is not that it works — it is that it fails so gracefully when it works, and so silently when it does not. The bad recommendations look exactly like the good ones.

**What I would try next:**
I would add a second stage to the pipeline that takes the top-10 scored songs and re-ranks them for diversity — making sure no two adjacent results share the same genre or artist. I would also replace the boolean `likes_acoustic` flag with a target float (0.0 to 1.0), so users can say "I prefer mostly acoustic but not exclusively." And I would add a simple confidence indicator: if the top score is below a threshold, print a message saying the system is operating outside its reliable range. That single change would make the system more honest without touching any of the scoring logic.
