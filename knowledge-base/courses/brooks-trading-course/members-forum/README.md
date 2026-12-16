# Brooks Trading Course members forum: staff answers per lesson

Read only, Dec 16 2026, from the members support forum (wpForo) through Nil's signed-in browser. Nothing was posted or changed.

## What's here
- One `<subforum>.jsonl` per forum section (mostly one per course lesson, 01 to 52, plus a few general sections).
- One record per useful question and answer. Staff answers first; member answers only when clearly useful, and marked as such.
- All candidate rules are **untested**.

## Who answers
- **admin**: the "BTC Admin" account (course staff).
- **moderator**: mostly the long-time moderator "ludopuig".
- **member**: other students. Treat as opinion, lower weight than staff.
- Al Brooks himself does not appear to answer in the forum.

## Record format (training-ready, one JSON object per line)
| field | meaning |
|---|---|
| id | `bf-<lesson>-<nnn>`, stable |
| source | "Brooks Trading Course members forum" |
| url | the topic page |
| lesson | course lesson number the section belongs to, or the section name |
| topic | short subject |
| date | date of the answering post (YYYY-MM-DD) |
| author_role | admin / moderator / member |
| kind | qa, rule, correction, reference |
| question | the student's question, paraphrased |
| answer | the answer, paraphrased in our words |
| quote | optional short quote under 15 words |
| tags | concept tags |
| tested | always false until the research loop tests it |

Paraphrased, not copied: the forum text belongs to its authors and the course.
Cite as: "Brooks forum, lesson 01, <url>, <date>, <role>".

When the build thread settles a KB-wide training format, convert these with a script; every field above maps directly.

## Coverage (Dec 16 2026)
- 950 topics read across 61 sections (all course-lesson sections 01 to 52, plus how-to-learn, encyclopedia, daily-report discussions, programming, how-long-to-become-profitable). The 772-topic "general trading discussion" section was not read.
- 457 records in 56 files, 349 of them staff answers. Sections 27, 28 and the empty 48/49/51 umbrella sections have no file.

## Most useful candidate rules (untested; record id in brackets)
Probabilities and targets
- Target by probability: a 60% setup uses reward = risk; a 40% setup uses reward = 2x risk (bf-30-001).
- A strong breakout is about 60% to reach reward = risk, about 40% to reach 2x risk (bf-30-015, bf-40-001).
- If the reward is smaller than the risk (scalp), you need over 80% winners (bf-20-001, bf-50-001).
- Any single reversal attempt works about 40%; minor reversals lead at most to a trading range (bf-21-003, bf-24-001).
- About 75% of bull channels end with a bear breakout, but each attempt is still about 40% (bf-14-005).
- A 20+ bar trading range's first breakout is near 50/50 (bf-12-001).
- On the open, about 50% of first breakouts from breakout mode fail (bf-48-003).
- After a 20-bar range breaks out, only about 20% chance the other side breaks by the close (bf-48-001).
- Globex high or low is tested on about 90% of day sessions (bf-encyclopedia-019).
- Ledge of 4+ matching bars: about 80% chance of a return within about 2 days; sources disagree on 2, 3 or 4 bars (bf-18-003, bf-18-004).

Entries and signals
- H2 beats H1 except in small-pullback trends; a close-based H1/H2 also counts (bf-09-021, bf-09-005).
- A small breakout does not reset the H1/H2 count (bf-51-003).
- A breakout bar closing on its high, far beyond the EMA and prior extremes, can be bought at its close (bf-18-001, bf-30-005).
- Always-in flips after one huge bar, two big bars, or three to five small bars (bf-30-005, bf-how-to-learn-010).
- More than about 20 bars into a trend, a run of trend bars is more likely a climax than a breakout (bf-29-006).
- In a trading range, sell strong bull bars in the top third and buy strong bear bars in the bottom third (bf-47-002).
- Strong bull bars near the EMA in a bear channel are usually traps; wait for a second entry (bf-encyclopedia-010).
- A channel is tight when pullbacks are under about twice the average bar height (bf-17-001).

Stops and management
- A tight stop past the signal bar only with with-trend pressure in the pullback and a good signal bar; else use the swing stop (bf-09-015).
- Moving to breakeven after the first target gets stopped out about 50% of the time (bf-09-014).
- Half off at the scalp target, rest runs: about 50% back to entry, 30-40% reach 2x risk (bf-40-002).
- Exit a swing when price returns to entry a second time (bf-39-001, bf-how-to-learn-018).
- FOMC: no new trades within 30 minutes; exit 5 to 10 minutes before if in a trade (bf-daily-reports-002).

## Known gaps and conflicts
- Many threads answer from a chart image we can't see; those records are thin.
- Bar-counting chapter is cited as book 2 (trends) in bf-01-003 and the trading-ranges book in bf-44-002.
- MTR "40% for 2x" is from initial risk; a member's ~900-trade backtest at fixed 2R won only 34% (bf-22-006, bf-22-007).
