# Brooks Trading Course paid lessons: notes per lesson

Read only, from Nil's own course membership, through his signed-in browser. Nothing in his account was changed.

**Method:** each lesson's English subtitles are read off the player at 4x speed, plus the slides, then written as paraphrased records in our own words. No full transcripts are kept here (the course text belongs to Al Brooks); a record holds at most one short quote under 15 words.

**Order:** the lessons marked High priority in [members-area-index.md](../members-area-index.md), a few at a time over the coming days.

**Files:** `<lesson>.jsonl` (records) and `<lesson>.md` (summary, candidate rules, conflicts).

## Record format (training-ready, one JSON object per line)
| field | meaning |
|---|---|
| id | `bl-<lesson>-<nnn>`, stable |
| source | "Brooks Trading Course, lesson <n> (<title>)" |
| url | the lesson page |
| lesson | lesson number |
| topic | short subject |
| time | span of the video, mm:ss-mm:ss |
| date_read | date we read it |
| author_role | al-brooks |
| kind | concept, rule, example, definition, warning, probability |
| text | what Al teaches in that span, paraphrased |
| rule | a testable if-then form for 5-minute bars (rules and probabilities only); our translation, not Al's words |
| quote | optional, under 15 words |
| tags | concept tags |
| tested | false until the research loop tests it |

## Progress
| Lesson | Title | Records | Gaps |
|---|---|---|---|
| [23A](23A.md) | Final Flags | 48 | captions at 15:58-16:02 and 18:39-18:41 partly caught |
| [13A](13A.md) | Always In | 54 | a few seconds of slide transitions |
| [13B](13B.md) | Always In (part 2) | 49 | short caption gaps near 05:39, 07:35, 09:12-11:08 |
| [13C](13C.md) | Always In (part 3): scalping and swing trading | 35 | 1-3 s lines near 03:28, 06:38, 08:04 |
| [14A](14A.md) | Trends (part 1): what a trend is; higher lows and lower highs | 49 | none missing; early cut-offs near 01:09 and 02:15 re-read |
| [14B](14B.md) | Trends (part 2): when not clear, a trading range; breakout is strongest; 80% rule | 48 | possible few-word gap at 21:12-21:17; tail 27:13-28:37 re-read |
| [14C](14C.md) | Trends (part 3): types of trends; traps; every channel is a flag (75%) | 46 | none missing; silent transitions only, read to 24:59 |
| [14D](14D.md) | Trends (part 4): Trend From The Open; trending trading ranges; broad channels and stairs | 50 | recap tail 31:01-31:28 not captured (summary only); read to 31:28 |
| [14E](14E.md) | Trends (part 5): tight channels; broad vs tight; small pullback trends and body gaps | 54 | none missing; silent 32:37-32:52; recap tail re-read after rewind; read to 32:52 |
| [15A](15A.md) | Breakouts (part 1): what a breakout is; 80% rule, most breakouts fail; reversal is a breakout; TR = BLSHS | 51 | none missing; silent transitions only; recap tail re-read after rewind; read to 30:24 |
| [15B](15B.md) | Breakouts (part 2): need follow-through; trends try to reverse, fade unconfirmed reversals; breakouts can begin small; managing strong breakouts | 49 | none missing; silent transitions only; recap tail re-read after rewind; read to 26:33; scratch paraphrased from 07:30 |
| [15C](15C.md) | Breakouts (part 3): a strong breakout usually has a second leg; exhaustion vs measuring gap; trading range breakouts, scalping and scaling in; after a range breakout | 60 | ~16:07-16:12 missed (batch cut, rewind failed); outro ~36:33-36:45 not read; silent transitions; read to 36:45 |
| [15D](15D.md) | Breakouts (part 4): 2nd-leg traps in ranges; signs of strong and weak breakouts; succeed or reverse, buy (or sell) for any reason after a strong breakout | 58 | none missing; 26:38-26:45 re-read after seek-back; weak bear slide partly read (mirror); silent transitions; read to 27:08 |
| [15E](15E.md) | Breakouts (part 5): exhaustion or measuring gap (late biggest bar 20+ bars in); climaxes usually lead to ranges; weaker breakouts have deeper pullbacks; the breakout test | 51 | none missing; 04:07-06:03 re-read after seek-back; silent transitions only; read to 34:13 |
| [15F](15F.md) | Breakouts (part 6): failed breakout, trend resumption or reversal; compare breakout and reversal strength; follow-through within ~10 bars or neutral; first reversal after a tight channel is minor | 46 | none missing; silent transitions only; read to 19:37 |
| [15G](15G.md) | Breakouts (part 7): 5-tick and 11-pip traps (target missed by one tick); profit targets create S/R; limit-order scalpers fade stop-entry traders; fade weak setups and scale in, exit at first entry | 49 | ~26:51-26:58 seen only as the review slide (batch ran past it; outro re-read after seek-back); silent transitions only; read to 27:22 |
| [15H](15H.md) | Breakouts (part 8): surprise bars (price is wrong; 60%, up to 70%, measured move; big bar big risk, buy 50% PB); 2nd-leg traps, look left; exhaustion of the biggest late bar, often one more leg; give-up bars give minor reversals | 58 | ~41:36-41:45 missed (video ran past between batches; seek-back landed at 41:46); short caption gaps ~19:15-19:19, 39:45-39:50; silent transitions; outro read after seek-back; read to 42:40 |
| [18A](18A.md) | Trading Ranges (part 1): pullback vs trading range (belief, not shape; ~20 bars to 50/50, 51-52% at 20-30 bars); minimum TR = 3 legs, 20 bars, below a major higher low; hallmarks confusion and disappointment; 80% of BO attempts fail; setups gravitate to 50% | 62 | none missing; ~35:47-36:32 ran on unseen between batches, re-read after seek-back to 35:27; silent transitions only; read to 36:32 |
| [18B](18B.md) | Trading Ranges (part 2): every TR has a reasonable buy and sell (DB bull flag vs LH MTR); BLSHS, scale in with limits a scalp apart, total risk = one trade; BOM is the exception to the 80% rule (50% first-BO failure, 50/50); bull BO above a bull channel fails 75% within ~5 bars vs 60% MM from a TR; 2nd-leg traps, look left | 56 | none missing; ~26:00-26:19 outro ran on unseen at first, re-read after seek-back to 25:58; silent transitions only; read to 26:19 |
| [18C](18C.md) | Trading Ranges (part 3): a TR of 20+ bars is BOM (resumption vs reversal ~50/50, first BO ~50%; reversal via MTR, resumption via DT/DB, triangle, wedge); channels become TRs (75%, targets), tight channel exception and 20+ bar tight channel climactic (70-75% 20 bars sideways-up); trend vs leg in TR checklist (consecutive big bars, follow-through); bears sell with limits first, then stops; BLSHS creates the TR | 56 | none missing; ~43:14-43:47 outro ran on unseen at first, re-read after seek-back to ~42:54 and again to ~43:23; silent transitions only; read to 43:47 |
| [18D](18D.md) | Trading Ranges (part 4): tight trading range (dead money, stop-entry scalps fail, wait for BO; 50/50 with slight MA and <20-bar tilt); broad TR entries by stop, limit and market orders; ledges (3+ identical highs/lows, 4-5+ stronger magnet; 80% break through, then 80% pullback into it, usually within 1-3 days, can take a week; not for forex); limit order market (buy/sell zones, scale in, wide stops; range >= 3x minimum scalp and 3x average bar; forex 10-pip target, 30-50 pip stop); MTR can form in a TTR (40%, 2 legs) | 56 | ~30:05-30:12 outro end not captured (video ended); ~29:37-30:05 ran on unseen at first, re-read after seek-back to ~29:03 and ~29:27; possible one-line gap ~01:29; silent transitions only; read to 30:05 |
| [18E](18E.md) | Trading Ranges (part 5): vacuum effect (magnets pull faster as price nears; edge overshoot then reversal; order flow above support/below resistance; reversals are technical, not news; best price probed on all timeframes); 2nd-leg traps beyond 20-50 bar extremes; beginners buy high, sell low; perverse logic: fade range breakouts (80% fail even strong), firms build climaxes to trap the other side, no pullback forces chasing, expect a second leg | 44 | none missing; outro read to 34:10 of 34:19 (rest is the end card); silent transitions only; read to 34:10 |
| [18F](18F.md) | Trading Ranges (part 6): don't bet on the BO (middle is a bad area, 80% fail, fade with BLSHS, scalp or winners turn to losers, close entries at the edges); strong BO checklist (big bar, follow-through 1-4 bars, consecutive trend bars, small tails, close beyond 40-60 bar extreme); TR can bend into a channel without a BO; buying/selling pressure (consecutive-bar runs, leg strength) hints BO direction; 50% of TRs break the wrong way first; early TR-day signs (first 5-10 bars: dojis, tails, overlap, 5+ reversals, flat MA, no gap, LOM, prior session TR, anxiety); TR day tests the open, open in middle third closes near the open (doji day) | 52 | none missing; ~20:28-20:33 ran on unseen at first, re-read after seek-back to ~20:02; outro read to 20:55 (rest is the end card); silent transitions only; read to 21:02 |
| [21A](21A.md) | Reversals (part 1): any change of direction or behaviour is a reversal (trend to TR at ~20 bars, even one tick, tails); minor (flag/TR, scalp) vs major trend reversal (~10+ bars); noise is a minor reversal, cannot be random; assume minor until a TL break lasting 10+ bars, then MTR ~40% (60% sideways/resumption); 5-bar counter-move too short, 30-bar balanced pullback raises odds; swing goal 2 legs, 20+ bars, reward > 2x risk; reversals begin with breakouts (give-up bar, every trend in a channel), trade reversal and BO the same (buy/sell the close, gap follow-through bar = eager traders); one-bar reversal after wedge of climaxes vs 20+ bar endless pullback clear after 2-3 big bars + FT; bear flags often break the wrong way, measuring gap | 50 | ~31:33-32:21 review recap not captured (video ran on through the review between batches; review slide titles read); silent transitions only; read to 32:30 |
| [21B](21B.md) | Reversals (part 2): a reversal is the earliest entry (biggest reward, smallest risk, low probability; never too late once Always In, many later setups); major reversal needs a new channel (TL break + break of the major HL/LH; LH MTR = H&S top); 80% rule: 80% of reversal attempts fail, in strong trends ~80% of resistance/support fails, but all trends end at S/R; counter-trend reversals scalp only, trapped traders exit at H2/H3/L2/wedge flags; biggest bars 20+ bars into a trend = exhaustion, bear BO below bear channel reverses within 5 bars ~75%; Trader's Equation: 2x-reward reversals ~40%, wait for strong BO ~60% with wider stop, no perfect trades; cup and handle = reversal + pullback (buy/sell the handle BO, often HL/LH MTR), micro cup and handle after flag BOs, fractal | 57 | ~30:34-30:47 review recap partly missed (video ran on between zooms; review slide read); silent transitions only; video ended by itself at 30:55, not restarted |
