# Ask Al: Trading the SPY (SPYDER)
- URL: https://www.brookstradingcourse.com/ask-al/trading-the-spy/
- Date: January 29, 2017 (Q&A of Oct 12, 2016; 2:27 audio plus full written answer)
- Citation id: "Brooks site, Ask Al: Trading the SPY (SPYDER)"
- Read as text on the public site, Dec 16 2026. Paraphrase below. **Directly relevant to our ETFs.**

## Questions and Al's answers
**Q1. Is it OK to trade 5,000 SPY shares with price action?** [markets-etfs-stocks, orders, breakouts, options]
- Yes: "The SPYDER is exactly the same as the Emini." 5,000 shares = 10 Emini contracts (500 shares ≈ 1
  contract); a very common size.
- Volume moved from SPY to the Emini over ~15 years; he thinks computers mainly trade the Emini.
- Main drawback: more false breakouts. A SPY signal can trigger on 1 SPY tick beyond a bar, whereas the
  Emini needs the equivalent of about 2.5 SPY ticks, so trades that trigger by 1–2 SPY ticks may not
  trigger in the Emini. The Emini has more money behind it, so its signals are more reliable; SPY has
  more bad trades and more slippage. He trades SPY mostly through options, rarely the shares.

## Ours (interpretation for 5-minute ETF code)
- Supports using Brooks's Emini patterns on SPY (and by extension the other liquid ETFs) unchanged.
- His warning is concrete: a 1-cent stop entry in SPY is finer than the Emini's 1-tick trigger
  (0.25 index points ≈ 2.5 cents in SPY at SPY ≈ ES / 10). Many 1-cent triggers are false breakouts the
  Emini never gave. Our default 1-cent entry offset should be tested against an Emini-equivalent offset.
- Thinner ETFs (UNG, XLE, XLF) should expect more false triggers and slippage than SPY; check fills.

## Candidate rules
- **QA11 (untested; mechanics variant).** Entry and stop offset = the Emini-tick equivalent instead of
  1 cent: offset = max($0.01, round(price × 0.25 / ES-equivalent level)), i.e. ≈ 0.004% of price (O; SPY
  ≈ $0.025 → 3 cents). Run all setups' stop entries with 1 cent vs this offset vs 0.1 × R20 (the
  existing variant). Basis Q1 (false breakouts by 1–2 SPY ticks). Extends rules.md section 1 mechanics
  variants.
