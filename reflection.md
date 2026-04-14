# Reflection: Profile Comparisons and What I Learned

---

## High-Energy Pop vs. Deep Intense Rock

Both profiles want high-energy, fast, non-acoustic music. The pop user wants happy vibes; the rock user wants something intense and hard-hitting. With default weights, both get their #1 pick easily — Sunrise City for pop, Storm Runner for rock — because the catalog happens to have one song that fits each perfectly.

What changed and why it matters: after the #1 result, the two lists diverge completely. The pop user's #2 is Gym Hero (still pop, genre bonus fires again). The rock user's #2 is Gym Hero too — but as a mood match, not a genre match, which is why its score drops from 3.47 to 2.98. The same song appears in both lists for different reasons. This reveals something real about how the scoring works: genre and mood are treated as separate checkboxes, so a song can qualify on mood for one user and on genre for another, and the system can't tell the difference.

For a non-programmer: imagine a music store where the pop section and the rock section both have Gym Hero on the shelf. It's in the pop section because it's pop, and it's in the "high-energy workout" display because it's intense. Two very different customers — one browsing pop, one looking for rock — both end up being recommended the same song, but for completely different reasons.

---

## Chill Lofi vs. Adversarial: Classical but Euphoric

The chill lofi user wants calm, acoustic, familiar-sounding music at low energy. The classical/euphoric user wants acoustic music too — but wants it to feel exciting and energetic (0.88 target). These two profiles share one trait (likes_acoustic) but almost nothing else.

What changed: the lofi user got a tight, satisfying cluster at the top (4.97, 4.96, 3.48). The classical/euphoric user got a much weaker #1 (2.84) and a confusing list — the #2 result (Neon Overflow, electronic/euphoric) feels more like what they described than their actual #1 (Morning Prelude, a quiet classical piece).

Why it makes sense (and doesn't): Morning Prelude ranked first because the genre string "classical" matched, and that bonus is worth 2.0 points. Neon Overflow ranked second because its mood (euphoric) and energy (0.95) were much closer to what the user asked for. But the system gave the genre match more credit than the mood and energy signals combined. The classical user asked for something euphoric and energetic, and the system pointed them to the most peaceful song in the catalog.

For a non-programmer: it's like asking for "an Italian restaurant that plays loud music for a party" and getting sent to a quiet, formal Italian place — because the word "Italian" counted for twice as much as the word "loud" or "party." The system heard the right genre but missed the whole point of the request.

---

## Adversarial: High Energy + Sad vs. Adversarial: No Genre Match

Both adversarial profiles are designed to confuse the system. The "high energy + sad" user has a genre in the catalog (r&b) but with conflicting preferences (sadness usually means low energy). The "no genre match" user has consistent preferences (intense, high energy) but a genre the catalog doesn't contain (metal).

What changed: the high-energy/sad user actually gets a surprisingly high top score (4.01) because genre + mood bonuses fire together. The no-genre-match user's top score is only 2.97. Paradoxically, having a genre in the catalog — even if it conflicts with your energy preference — helps more than having perfect energy and mood alignment without a genre match.

Why this is a real problem: in a real music service, a user who wants high-energy sad music (think: dramatic, cinematic, emotional but intense) would expect songs like powerful orchestral pieces or melancholic hip-hop. The system gives them Empty Glass — a slow, quiet r&b ballad — because the formula cannot tell the difference between "sad song" and "sad song you want to run to." The score looks confident (4.01 out of 5.0) but the recommendation is wrong. A confident wrong answer is often worse than an uncertain right one.

For a non-programmer: the system is like a librarian who reads the genre and mood labels on your request card very carefully, but doesn't notice that "sad" and "energy 0.9" are contradictory. She gives you the book that best fits your genre and mood labels, without stopping to ask: "wait, do you want something slow and tearful, or something intense and dramatic?"

---

## What the Experiment Taught Me (Step 3)

When I doubled the energy weight and halved the genre weight, the #1 result for the pop/happy user didn't change (Sunrise City still won) — but #2 and #3 swapped. Rooftop Lights moved from #3 to #2, ahead of Gym Hero. Rooftop Lights has happy mood and nearly perfect energy; Gym Hero has a genre match but a different mood. Under the new weights, mood + energy beat genre alone.

This taught me that weights are not just numbers — they encode a theory about what matters to listeners. The default weights say: "what genre you like is more important than how energetic the music is." The experiment weights say the opposite. Neither is objectively right. In a real system, you would learn these weights from actual listening data and let different users have different weight profiles.

---

## One Surprising Thing

The most surprising discovery was how confident the system sounds even when it is wrong. Every recommendation comes with a score out of 5.0 and a list of reasons that look authoritative ("genre match (+2.0), mood match (+1.5)"). But in the adversarial classical/euphoric case, the top result is a peaceful piano piece recommended to someone who wanted high-energy excitement — and the explanation reads as if the system is completely sure. There is no mechanism to say "I matched your genre, but I want to flag that the mood and energy are quite different from what you described." Confidence without calibration is one of the ways real recommenders mislead users.
