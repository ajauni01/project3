# Music Recommender Simulation

## Project Summary

This recommender reads a catalog of 18 songs from `data/songs.csv` and matches them to a user profile using a weighted feature-scoring rule. Each song is scored independently on genre, mood, energy proximity, and acoustic preference. Songs are then ranked by score and the top-k results are returned with a plain-language explanation of why each was chosen. The system ships as both an OOP class (`Recommender`) and a functional pipeline (`recommend_songs`) that can be called from the command line.

---

## How The System Works

### Features each `Song` stores

| Feature | Type | What it captures |
|---|---|---|
| `genre` | string | Musical category (pop, lofi, rock, jazz, ambient, synthwave, indie pop) |
| `mood` | string | Emotional tone (happy, chill, intense, focused, relaxed, moody) |
| `energy` | float 0-1 | Intensity and activity level |
| `tempo_bpm` | float | Beats per minute |
| `valence` | float 0-1 | Musical positiveness |
| `danceability` | float 0-1 | How suitable the song is for dancing |
| `acousticness` | float 0-1 | Likelihood the song is acoustic |

### What `UserProfile` stores

- `favorite_genre` — the genre the user most wants to hear
- `favorite_mood` — the emotional tone they are looking for
- `target_energy` — their preferred intensity level (0.0 = very calm, 1.0 = very intense)
- `likes_acoustic` — boolean preference for acoustic vs. produced sound

### Algorithm Recipe (Step 3)

The finalized scoring formula — arrived at after experimenting with different weights (see Experiments section):

```
score = genre_match + mood_match + energy_proximity + acoustic_bonus
```

| Component | Points | Formula | Reasoning |
|---|---|---|---|
| Genre match | +2.0 | exact string match | Genre is the clearest, most intentional signal a user can express; it deserves the highest weight |
| Mood match | +1.5 | exact string match | Mood captures the emotional context the user is in; slightly less decisive than genre but more so than energy |
| Energy proximity | 0 – 1.0 | `1.0 - \|song.energy - user.target_energy\|` | Continuous falloff — small mismatches incur only a small penalty rather than a hard cutoff |
| Acoustic bonus | +0.5 | +0.5 if acousticness aligns with `likes_acoustic` flag | Acts as a tiebreaker; kept small so it never overrides genre or mood |

**Maximum possible score: 5.0**

**Potential bias from these weights:** The genre weight (2.0) is so dominant that a song matching the user's genre but mismatching their energy will nearly always beat a song with perfect energy but the wrong genre. This could surface low-energy songs to a high-energy user as long as the genre matches — a case where the "algorithm recipe" could feel wrong to a real listener.

### Data Flow Diagram (Step 4)

```mermaid
flowchart TD
    A["User Prefs\n(genre, mood, energy, likes_acoustic)"] --> B
    B["Load data/songs.csv\n(18 songs)"] --> C
    C --> D

    subgraph LOOP["The Loop — runs once per song"]
        D["Pick next song from catalog"]
        D --> E["Compute Score\n+2.0 genre match\n+1.5 mood match\n+0–1.0 energy proximity\n+0.5 acoustic bonus"]
        E --> F{"More songs?"}
        F -- Yes --> D
    end

    F -- No --> G["Scored list of all 18 songs"]
    G --> H["Sort by score (descending)"]
    H --> I["Return Top K Recommendations\nwith explanations"]
```

### How songs are chosen (Ranking Rule)

All 18 songs are scored independently, then sorted by score descending. The top-k songs are returned. The ranking step handles list-level concerns that the per-song scoring rule ignores — for example, without a separate ranking step there would be no place to enforce diversity or business rules like "never return two songs from the same artist in a row."

---

## Terminal Output — Stress Test (Phase 4)

`python3 src/main.py` runs all six profiles plus the weight experiment.

### Standard Profiles

**High-Energy Pop** — all four signals fire on Sunrise City; big score drop after #2 when genre stops matching.

```
==================================================================
  High-Energy Pop
==================================================================
  genre=pop  |  mood=happy  |  energy=0.90  |  non-acoustic
------------------------------------------------------------------
  #1  Sunrise City  —  Neon Echo        Score: 4.92  genre match (+2.0), mood match (+1.5), energy similarity (+0.92), non-acoustic match (+0.5)
  #2  Gym Hero  —  Max Pulse            Score: 3.47  genre match (+2.0), energy similarity (+0.97), non-acoustic match (+0.5)
  #3  Rooftop Lights  —  Indigo Parade  Score: 2.86  mood match (+1.5), energy similarity (+0.86), non-acoustic match (+0.5)
  #4  Storm Runner  —  Voltline         Score: 1.49  energy similarity (+0.99), non-acoustic match (+0.5)
  #5  Block Party Anthem  —  Crown Dist Score: 1.47  energy similarity (+0.97), non-acoustic match (+0.5)
```

**Chill Lofi** — near-tie at the top (4.97 vs 4.96) because both lofi/chill songs differ by only 0.01 energy proximity.

```
  #1  Library Rain  —  Paper Lanterns   Score: 4.97  genre match (+2.0), mood match (+1.5), energy similarity (+0.97), acoustic match (+0.5)
  #2  Midnight Coding  —  LoRoom        Score: 4.96  genre match (+2.0), mood match (+1.5), energy similarity (+0.96), acoustic match (+0.5)
  #3  Focus Flow  —  LoRoom             Score: 3.48  genre match (+2.0), energy similarity (+0.98), acoustic match (+0.5)
```

**Deep Intense Rock** — only one rock song; after Storm Runner, scores collapse below 3.0.

```
  #1  Storm Runner  —  Voltline         Score: 4.96  genre match (+2.0), mood match (+1.5), energy similarity (+0.96), non-acoustic match (+0.5)
  #2  Gym Hero  —  Max Pulse            Score: 2.98  mood match (+1.5), energy similarity (+0.98), non-acoustic match (+0.5)
  #3  Neon Overflow  —  Flux State      Score: 1.50  energy similarity (+1.00), non-acoustic match (+0.5)
```

### Adversarial Profiles

**High Energy + Sad** — genre + mood bonuses overpower the energy mismatch; a slow sad song ranks #1 for someone wanting high-energy music.

```
  #1  Empty Glass  —  Velvet & Co.      Score: 4.01  genre match (+2.0), mood match (+1.5), energy similarity (+0.51)
  #2  Golden Hour Kiss  —  Velvet & Co. Score: 2.68  genre match (+2.0), energy similarity (+0.68)
```

**Genre Not in Catalog (metal)** — no genre bonus fires; max score is only 2.97. The system has no way to signal it is operating outside its range.

```
  #1  Storm Runner  —  Voltline         Score: 2.97  mood match (+1.5), energy similarity (+0.97), non-acoustic match (+0.5)
  #2  Gym Hero  —  Max Pulse            Score: 2.95  mood match (+1.5), energy similarity (+0.95), non-acoustic match (+0.5)
```

**Classical but Euphoric + High Energy** — genre dominance at its worst: Morning Prelude (a quiet piano piece) ranks above Neon Overflow, which actually matches mood and energy.

```
  #1  Morning Prelude  —  Clara Voss    Score: 2.84  genre match (+2.0), energy similarity (+0.34), acoustic match (+0.5)
  #2  Neon Overflow  —  Flux State      Score: 2.43  mood match (+1.5), energy similarity (+0.93)
```

### Step 3 Experiment — energy×2 / genre×0.5

With default weights Gym Hero is #2; with shifted weights Rooftop Lights jumps to #2 because better energy + mood alignment beats a bare genre match.

```
DEFAULT   #2  Gym Hero        3.47   genre match (+2.0), energy similarity (+0.97), non-acoustic match (+0.5)
SHIFTED   #2  Rooftop Lights  3.72   mood match (+1.5), energy similarity (+1.72), non-acoustic match (+0.5)
```

Storm Runner also moved from score 1.49 → 2.48, demonstrating that doubling the energy weight rewards near-perfect energy alignment even without genre or mood matches.

---

## Getting Started

### Setup

1. Create a virtual environment (optional but recommended):

   ```bash
   python -m venv .venv
   source .venv/bin/activate      # Mac or Linux
   .venv\Scripts\activate         # Windows
   ```

2. Install dependencies

   ```bash
   pip install -r requirements.txt
   ```

3. Run the app from the project root:

   ```bash
   cd src && python main.py
   ```

### Running Tests

```bash
pytest
```

You can add more tests in `tests/test_recommender.py`.

---

## Experiments You Tried

**Experiment 1 — Genre weight from 2.0 to 0.5**

When genre weight was dropped to 0.5, songs with a strong energy match started outranking songs in the user's favorite genre. A lofi user got a synthwave song (Night Drive Loop, energy 0.75) ranked above a lofi song (Focus Flow, energy 0.40) simply because the energy was closer to a mid-range target. Genre match is the most intentional signal a user can express, so the high weight (2.0) was restored.

**Experiment 2 — Adding tempo to the score**

Adding `1.0 - abs(song.tempo_bpm - user.target_bpm) / 200` created score ties that were hard to interpret and required users to specify a tempo preference. Since tempo correlates loosely with energy, it added noise without adding useful signal for the small 10-song catalog. Removed.

**Experiment 3 — Different user profiles**

| Profile | #1 Result | Score | Observation |
|---|---|---|---|
| Pop / happy / energy 0.8 | Sunrise City | 4.98 | Correct intuition — genre + mood + energy all matched |
| Lofi / chill / acoustic, energy 0.38 | Library Rain | 4.97 | Top two results very close (4.97 vs 4.96) because both lofi/chill songs differ by only 0.03 energy |
| Rock / intense / energy 0.9 | Storm Runner | 4.99 | Only one rock song in catalog; rank-2 onward fell to mood-only matches |

**Experiment 4 — User with no genre in catalog**

A user with `genre="country"` received no genre bonus for any song. The top result was determined entirely by mood and energy, which produced reasonable but generic results. This exposed how thin the catalog is for uncommon genres.

---

## Limitations and Risks

- **Small catalog:** 18 songs still means results feel repetitive for niche preferences; a genre with only one song in the catalog will always surface that same song first.
- **Genre dominance:** The 2.0 genre weight means a song with a perfect genre match but mismatched energy will almost always beat a song with no genre match but perfect everything else. This can surface low-energy songs to high-energy users if they share a genre.
- **No diversity enforcement:** All top results for a lofi user are lofi songs. A real playlist needs variety to hold attention.
- **Binary acoustic preference:** A user who "sometimes likes acoustic" has no way to express that — the flag is on or off.
- **No feedback loop:** The system cannot learn from listening history. Every session starts from scratch.
- **Catalog bias:** Even at 18 songs, the catalog leans toward Western English-language music; non-English music is entirely absent.
- **Valence and danceability are unused:** These features are loaded but never factored into the score, which means the system ignores whether a song sounds "positive" or is good for dancing.

---

## Reflection

Building this system made visible something that is usually invisible in apps like Spotify: every number in a recommendation is a deliberate human choice about what matters. Choosing a genre weight of 2.0 instead of 1.0 is a value judgment — it says "what genre you like tells me more about you than anything else." That judgment could be wrong for users who care more about energy than genre, and there is no way to know unless you test with real users. The system also showed how fast catalog size becomes a ceiling: with 10 songs, a good scoring rule quickly runs out of headroom.

The bias question was more subtle. Because the catalog reflects a specific slice of taste — mostly English-language, mostly Western genres, mostly positive-to-neutral moods — a user whose taste lives outside that slice will always get results that feel off, no matter how well the scoring rule is tuned. The data shapes the recommendations before the algorithm even runs. This is the same dynamic behind real-world recommenders that steer listeners toward mainstream music: the catalog, not just the algorithm, contains the bias. Human judgment still matters in deciding what songs to include in the catalog in the first place, and in deciding whose tastes the system is actually designed to serve.

---

## Model Card

See [model_card.md](model_card.md) for the full model card.

