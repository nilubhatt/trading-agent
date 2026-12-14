# Course strategies on past data, 2026-12-14

Period: 2016-01-04 to 2026-12-11. Alpaca SIP 5-minute bars, regular hours, after spread, slippage and fees. Each year is a fresh $100,000 account with the real engine, risk gate, sit-out rule and the 1% / 10% stops. Each strategy runs alone on its group.

## Verdict

- **No strategy passed every test.** None is ready to paper trade on these results.

A pass needs: money made over the period and in at least 70% of years including the latest; beating the current settings (the placeholder) the same way; beating 95% of random-entry runs with the same exits; deflated Sharpe at least 0.95; overfitting probability under 0.20; every trade invariant and replay check holding.

## What the numbers say (analyst notes)

- No edge in any of the 18 strategy-group pairs. Every one lost money over the 11 years, and none passed the deflated Sharpe check (all 0.00).
- Closest: **fib_pullback** lost least in every group, beat the placeholder in 7, 11 and 10 of 11 years, and beat 84%, 100% and 90% of random-entry runs. **bollinger_third_pierce** trades rarely and lost little. **ma_cross_trend** on commodities beat 99% of random runs. All still lost money.
- Common pattern: the average winning trade was $50-91 and the average loser $33-87, with win rates of 28-49%. Winners rarely reach the $100 aim before the breakeven stop, trailing stop or the 15:55 close takes them out, and spread and fees cost a few dollars a trade. The shared exit rules may be the drag, not only the entries.
- Random entries with the same exits also lose money in every group (median about -$1,000 to -$9,800 over the last two years), which points the same way.
- Sectors had the most trades whose loss went above the $100 budget (137-349 per strategy), from fills worse than the sizing price: the pending sizing buffer decision.
- Machinery checks held: 180 of 180 replayed sessions identical; no overnight holds and no trades after a stop.

## equity_index (SPY, QQQ, IWM)

| Strategy | Net (all years) | Years positive | Beat placeholder | Random beaten | Deflated Sharpe | Overfit prob. | Trades | Win rate | Passed |
|---|---|---|---|---|---|---|---|---|---|
| orb_placeholder (current) | $-28,306 | 2/11 | n/a | n/a | n/a | n/a | 7770 | n/a | n/a |
| false_break_fade | $-67,199 | 0/11 | 2/11 | 0% (200) | 0.00 | 0.01 | 6223 | 36% | no |
| breakout_retest | $-34,618 | 0/11 | 5/11 | 40% (200) | 0.00 | 0.51 | 4265 | 42% | no |
| candle_at_level | $-66,880 | 0/11 | 2/11 | 8% (200) | 0.00 | 0.00 | 6091 | 38% | no |
| fib_pullback | $-7,380 | 4/11 | 7/11 | 84% (200) | 0.00 | 0.17 | 4703 | 49% | no |
| bollinger_third_pierce | $-8,233 | 2/11 | 8/11 | 60% (200) | 0.00 | 0.00 | 912 | 38% | no |
| ma_cross_trend | $-24,064 | 2/11 | 5/11 | 40% (200) | 0.00 | 0.40 | 6096 | 35% | no |

Per ETF, all years summed, vs holding $50,000 of that ETF each year:

| Strategy | SPY net | SPY hold | QQQ net | QQQ hold | IWM net | IWM hold |
|---|---|---|---|---|---|---|
| orb_placeholder | $-6,275 | $80,888 | $-9,376 | $113,950 | $-12,655 | $55,619 |
| false_break_fade | $-18,300 | $80,888 | $-21,994 | $113,950 | $-26,905 | $55,619 |
| breakout_retest | $-4,950 | $80,888 | $-16,243 | $113,950 | $-13,425 | $55,619 |
| candle_at_level | $-17,692 | $80,888 | $-20,888 | $113,950 | $-28,300 | $55,619 |
| fib_pullback | $-3,458 | $80,888 | $-3,172 | $113,950 | $-750 | $55,619 |
| bollinger_third_pierce | $-2,130 | $80,888 | $-4,442 | $113,950 | $-1,661 | $55,619 |
| ma_cross_trend | $-3,253 | $80,888 | $-12,802 | $113,950 | $-8,009 | $55,619 |

By year (net of each strategy, fresh $100,000 account):

| Year | SPY hold ($100k) | orb_placeholder | false_break_fade | breakout_retest | candle_at_level | fib_pullback | bollinger_third_pierce | ma_cross_trend |
|---|---|---|---|---|---|---|---|---|
| 2016 | $13,311 | $-6,179 | $-5,830 | $-2,353 | $-8,060 | $197 | $-488 | $-5,784 |
| 2017 | $20,899 | $-3,894 | $-7,832 | $-4,738 | $-7,785 | $-3,021 | $-1,808 | $-4,754 |
| 2018 | $-5,267 | $-5,027 | $-7,779 | $-3,841 | $-9,985 | $-1,017 | $569 | $6,248 |
| 2019 | $33,341 | $-2,307 | $-8,082 | $-1,694 | $-7,471 | $-5,323 | $268 | $-5,619 |
| 2020 | $17,707 | $-6,398 | $-1,294 | $-2,618 | $-5,547 | $1,708 | $-1,254 | $-1,220 |
| 2021 | $28,218 | $2,272 | $-7,688 | $-4,164 | $-5,844 | $-776 | $-1,031 | $-1,856 |
| 2022 | $-18,407 | $-3,705 | $-6,223 | $-3,128 | $-8,040 | $2,460 | $-2,228 | $-1,215 |
| 2023 | $25,551 | $-1,717 | $-2,180 | $-2,217 | $-1,171 | $2,694 | $-222 | $1,370 |
| 2024 | $25,703 | $-167 | $-9,760 | $-4,692 | $-4,045 | $-1,724 | $-1,266 | $-4,537 |
| 2025 | $17,043 | $-1,430 | $-7,423 | $-3,331 | $-7,816 | $-452 | $-197 | $-3,589 |
| 2026 | $3,676 | $246 | $-3,108 | $-1,841 | $-1,117 | $-2,127 | $-576 | $-3,107 |

- **false_break_fade** failed: lost money over the period ($-67,199); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 2 of 11 years (needs 70% and the latest); beat 0% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 18 variants (needs 0.95).
- **breakout_retest** failed: lost money over the period ($-34,618); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 5 of 11 years (needs 70% and the latest); beat 40% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 18 variants (needs 0.95); overfitting probability 0.51 (needs under 0.20).
- **candle_at_level** failed: lost money over the period ($-66,880); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 2 of 11 years (needs 70% and the latest); beat 8% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 18 variants (needs 0.95).
- **fib_pullback** failed: lost money over the period ($-7,380); made money in 4 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 7 of 11 years (needs 70% and the latest); beat 84% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 18 variants (needs 0.95).
- **bollinger_third_pierce** failed: lost money over the period ($-8,233); made money in 2 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 8 of 11 years (needs 70% and the latest); beat 60% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 18 variants (needs 0.95).
- **ma_cross_trend** failed: lost money over the period ($-24,064); made money in 2 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 5 of 11 years (needs 70% and the latest); beat 40% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 18 variants (needs 0.95); overfitting probability 0.40 (needs under 0.20).

## sectors (XLK, XLF, XLE)

| Strategy | Net (all years) | Years positive | Beat placeholder | Random beaten | Deflated Sharpe | Overfit prob. | Trades | Win rate | Passed |
|---|---|---|---|---|---|---|---|---|---|
| orb_placeholder (current) | $-94,640 | 0/11 | n/a | n/a | n/a | n/a | 6273 | n/a | n/a |
| false_break_fade | $-98,652 | 0/11 | 3/11 | 8% (200) | 0.00 | 0.34 | 4841 | 35% | no |
| breakout_retest | $-90,243 | 0/11 | 6/11 | 42% (200) | 0.00 | 0.33 | 3647 | 36% | no |
| candle_at_level | $-110,047 | 0/11 | 2/11 | 0% (200) | 0.00 | 0.00 | 3790 | 34% | no |
| fib_pullback | $-54,715 | 0/11 | 11/11 | 100% (200) | 0.00 | 0.00 | 4615 | 42% | no |
| bollinger_third_pierce | $-26,329 | 0/11 | 11/11 | 4% (200) | 0.00 | 0.00 | 778 | 30% | no |
| ma_cross_trend | $-92,053 | 0/11 | 5/11 | 50% (200) | 0.00 | 0.79 | 5696 | 28% | no |

Per ETF, all years summed, vs holding $50,000 of that ETF each year:

| Strategy | XLK net | XLK hold | XLF net | XLF hold | XLE net | XLE hold |
|---|---|---|---|---|---|---|
| orb_placeholder | $-32,042 | $129,128 | $-32,119 | $61,414 | $-30,480 | $74,460 |
| false_break_fade | $-38,261 | $129,128 | $-26,436 | $61,414 | $-33,955 | $74,460 |
| breakout_retest | $-29,707 | $129,128 | $-32,029 | $61,414 | $-28,507 | $74,460 |
| candle_at_level | $-35,607 | $129,128 | $-35,446 | $61,414 | $-38,994 | $74,460 |
| fib_pullback | $-18,596 | $129,128 | $-17,864 | $61,414 | $-18,256 | $74,460 |
| bollinger_third_pierce | $-10,633 | $129,128 | $-6,894 | $61,414 | $-8,801 | $74,460 |
| ma_cross_trend | $-30,421 | $129,128 | $-26,635 | $61,414 | $-34,998 | $74,460 |

By year (net of each strategy, fresh $100,000 account):

| Year | SPY hold ($100k) | orb_placeholder | false_break_fade | breakout_retest | candle_at_level | fib_pullback | bollinger_third_pierce | ma_cross_trend |
|---|---|---|---|---|---|---|---|---|
| 2016 | $13,311 | $-10,031 | $-9,932 | $-9,618 | $-9,944 | $-7,127 | $-2,978 | $-9,760 |
| 2017 | $20,899 | $-9,955 | $-9,969 | $-10,092 | $-10,075 | $-9,345 | $-1,857 | $-9,989 |
| 2018 | $-5,267 | $-9,929 | $-9,951 | $-10,050 | $-10,054 | $-6,407 | $-2,574 | $-9,993 |
| 2019 | $33,341 | $-10,079 | $-9,954 | $-9,970 | $-10,032 | $-5,974 | $-880 | $-9,763 |
| 2020 | $17,707 | $-9,940 | $-9,996 | $-9,999 | $-9,994 | $-3,296 | $-3,133 | $-10,019 |
| 2021 | $28,218 | $-9,821 | $-9,996 | $-8,981 | $-10,022 | $-5,069 | $-1,382 | $-8,792 |
| 2022 | $-18,407 | $-6,058 | $-8,059 | $-9,553 | $-9,955 | $-2,217 | $-3,932 | $-6,602 |
| 2023 | $25,551 | $-8,242 | $-8,912 | $-5,329 | $-10,005 | $-4,166 | $-2,960 | $-5,879 |
| 2024 | $25,703 | $-7,751 | $-8,936 | $-5,527 | $-10,049 | $-5,228 | $-2,489 | $-7,784 |
| 2025 | $17,043 | $-6,970 | $-8,468 | $-7,035 | $-10,020 | $-2,997 | $-3,013 | $-6,801 |
| 2026 | $3,676 | $-5,864 | $-4,480 | $-4,088 | $-9,898 | $-2,888 | $-1,131 | $-6,672 |

- **false_break_fade** failed: lost money over the period ($-98,652); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 3 of 11 years (needs 70% and the latest); beat 8% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 18 variants (needs 0.95); overfitting probability 0.34 (needs under 0.20).
- **breakout_retest** failed: lost money over the period ($-90,243); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 6 of 11 years (needs 70% and the latest); beat 42% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 18 variants (needs 0.95); overfitting probability 0.33 (needs under 0.20).
- **candle_at_level** failed: lost money over the period ($-110,047); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 2 of 11 years (needs 70% and the latest); beat 0% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 18 variants (needs 0.95).
- **fib_pullback** failed: lost money over the period ($-54,715); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); deflated Sharpe 0.00 after 18 variants (needs 0.95).
- **bollinger_third_pierce** failed: lost money over the period ($-26,329); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat 4% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 18 variants (needs 0.95).
- **ma_cross_trend** failed: lost money over the period ($-92,053); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 5 of 11 years (needs 70% and the latest); beat 50% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 18 variants (needs 0.95); overfitting probability 0.79 (needs under 0.20).

## commodities (UNG, GLD)

| Strategy | Net (all years) | Years positive | Beat placeholder | Random beaten | Deflated Sharpe | Overfit prob. | Trades | Win rate | Passed |
|---|---|---|---|---|---|---|---|---|---|
| orb_placeholder (current) | $-44,629 | 0/11 | n/a | n/a | n/a | n/a | 5254 | n/a | n/a |
| false_break_fade | $-44,254 | 0/11 | 5/11 | 52% (200) | 0.00 | 0.78 | 3881 | 29% | no |
| breakout_retest | $-29,481 | 0/11 | 8/11 | 49% (200) | 0.00 | 0.00 | 2592 | 34% | no |
| candle_at_level | $-50,996 | 0/11 | 4/11 | 2% (200) | 0.00 | 0.00 | 3915 | 32% | no |
| fib_pullback | $-20,124 | 0/11 | 10/11 | 90% (200) | 0.00 | 0.01 | 3330 | 44% | no |
| bollinger_third_pierce | $-10,653 | 0/11 | 11/11 | 4% (200) | 0.00 | 0.00 | 631 | 31% | no |
| ma_cross_trend | $-28,170 | 0/11 | 10/11 | 99% (200) | 0.00 | 0.19 | 4139 | 29% | no |

Per ETF, all years summed, vs holding $50,000 of that ETF each year:

| Strategy | UNG net | UNG hold | GLD net | GLD hold |
|---|---|---|---|---|
| orb_placeholder | $-10,547 | $-84,051 | $-34,082 | $68,850 |
| false_break_fade | $-8,264 | $-84,051 | $-35,990 | $68,850 |
| breakout_retest | $-6,912 | $-84,051 | $-22,569 | $68,850 |
| candle_at_level | $-12,167 | $-84,051 | $-38,829 | $68,850 |
| fib_pullback | $-3,933 | $-84,051 | $-16,191 | $68,850 |
| bollinger_third_pierce | $-4,479 | $-84,051 | $-6,174 | $68,850 |
| ma_cross_trend | $-4,842 | $-84,051 | $-23,328 | $68,850 |

By year (net of each strategy, fresh $100,000 account):

| Year | SPY hold ($100k) | orb_placeholder | false_break_fade | breakout_retest | candle_at_level | fib_pullback | bollinger_third_pierce | ma_cross_trend |
|---|---|---|---|---|---|---|---|---|
| 2016 | $13,311 | $-3,847 | $-4,792 | $-2,934 | $-4,379 | $-2,711 | $-350 | $-3,098 |
| 2017 | $20,899 | $-4,427 | $-5,706 | $-4,032 | $-6,318 | $-2,794 | $-788 | $-2,808 |
| 2018 | $-5,267 | $-8,527 | $-4,123 | $-4,835 | $-5,278 | $-2,130 | $-1,279 | $-4,190 |
| 2019 | $33,341 | $-4,893 | $-4,796 | $-740 | $-5,731 | $-2,380 | $-1,024 | $-2,576 |
| 2020 | $17,707 | $-1,360 | $-2,840 | $-3,248 | $-3,945 | $-156 | $-453 | $-3,719 |
| 2021 | $28,218 | $-4,323 | $-3,357 | $-1,878 | $-2,735 | $-1,113 | $-1,304 | $-3,066 |
| 2022 | $-18,407 | $-2,167 | $-4,551 | $-3,671 | $-4,775 | $-1,570 | $-1,396 | $-104 |
| 2023 | $25,551 | $-4,422 | $-3,667 | $-2,741 | $-3,370 | $-2,872 | $-1,156 | $-3,493 |
| 2024 | $25,703 | $-4,841 | $-4,240 | $-1,075 | $-3,915 | $-1,468 | $-445 | $-3,182 |
| 2025 | $17,043 | $-2,228 | $-2,534 | $-477 | $-4,929 | $-2,394 | $-1,081 | $-958 |
| 2026 | $3,676 | $-3,595 | $-3,648 | $-3,849 | $-5,621 | $-538 | $-1,377 | $-975 |

- **false_break_fade** failed: lost money over the period ($-44,254); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 5 of 11 years (needs 70% and the latest); beat 52% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 18 variants (needs 0.95); overfitting probability 0.78 (needs under 0.20).
- **breakout_retest** failed: lost money over the period ($-29,481); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 8 of 11 years (needs 70% and the latest); beat 49% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 18 variants (needs 0.95).
- **candle_at_level** failed: lost money over the period ($-50,996); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 4 of 11 years (needs 70% and the latest); beat 2% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 18 variants (needs 0.95).
- **fib_pullback** failed: lost money over the period ($-20,124); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat 90% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 18 variants (needs 0.95).
- **bollinger_third_pierce** failed: lost money over the period ($-10,653); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat 4% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 18 variants (needs 0.95).
- **ma_cross_trend** failed: lost money over the period ($-28,170); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); deflated Sharpe 0.00 after 18 variants (needs 0.95).

