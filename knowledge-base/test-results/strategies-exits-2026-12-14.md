# Course strategies on past data with new exit rules, 2026-12-14

Period: 2016-01-04 to 2026-12-11. Alpaca SIP 5-minute bars, regular hours, after spread, slippage and fees. Each year is a fresh $100,000 account with the real engine, risk gate, sit-out rule and the 1% / 10% stops. Each strategy runs alone on its group.

## Verdict

- **No strategy passed every test.** None is ready to paper trade on these results.

A pass needs: money made over the period and in at least 70% of years including the latest; beating the current settings (the placeholder) the same way; beating 95% of random-entry runs with the same exits; deflated Sharpe at least 0.95; overfitting probability under 0.20; every trade invariant and replay check holding.

## Exit rule sets tried

Each strategy was run on every set for all years; the set with the best total went through the full ladder. Every set tried counts as a trial in the deflated Sharpe and sits in the overfitting check. The placeholder row uses today's rules.

- **current**: today's rules (breakeven and trail from $100 profit)
- **later_breakeven**: breakeven and trail from $150 instead of $100
- **late_wide_trail**: breakeven from $200, then a trail 3 ATRs behind the best price
- **target_1.5x**: take profit at $150 (1.5x the risk), today's breakeven and trail before that
- **target_2x**: take profit at $200 (2x the risk), breakeven from $100, no trail before the target

### equity_index: total net over all years by exit set

| Strategy | current | later_breakeven | late_wide_trail | target_1.5x | target_2x | Picked |
|---|---|---|---|---|---|---|
| false_break_fade | $-67,199 (0/11) | $-59,831 (1/11) | $-54,454 (2/11) | $-59,192 (0/11) | $-59,093 (0/11) | late_wide_trail |
| breakout_retest | $-34,618 (0/11) | $-32,248 (0/11) | $-15,156 (2/11) | $-25,761 (0/11) | $-20,442 (1/11) | late_wide_trail |
| candle_at_level | $-66,880 (0/11) | $-64,066 (0/11) | $-62,317 (0/11) | $-60,318 (0/11) | $-67,227 (0/11) | target_1.5x |
| fib_pullback | $-7,380 (4/11) | $-1,350 (5/11) | $2,205 (6/11) | $-5,942 (4/11) | $-435 (6/11) | late_wide_trail |
| bollinger_third_pierce | $-8,233 (2/11) | $-8,212 (2/11) | $-8,322 (2/11) | $-7,254 (2/11) | $-6,867 (2/11) | target_2x |
| ma_cross_trend | $-24,064 (2/11) | $-16,350 (3/11) | $-8,911 (4/11) | $-19,450 (3/11) | $-12,941 (4/11) | late_wide_trail |

(In brackets: years with a profit.)

## equity_index (SPY, QQQ, IWM)

| Strategy | Net (all years) | Years positive | Beat placeholder | Random beaten | Deflated Sharpe | Overfit prob. | Trades | Win rate | Passed |
|---|---|---|---|---|---|---|---|---|---|
| orb_placeholder (current) | $-28,306 | 2/11 | n/a | n/a | n/a | n/a | 7770 | n/a | n/a |
| false_break_fade | $-54,454 | 2/11 | 3/11 | 25% (200) | 0.00 | 0.02 | 6157 | 23% | no |
| breakout_retest | $-15,156 | 2/11 | 5/11 | 40% (200) | 0.00 | 0.32 | 4265 | 30% | no |
| candle_at_level | $-60,318 | 0/11 | 1/11 | 12% (200) | 0.00 | 0.00 | 6142 | 38% | no |
| fib_pullback | $2,205 | 6/11 | 7/11 | 84% (200) | 0.00 | 0.18 | 4703 | 45% | no |
| bollinger_third_pierce | $-6,867 | 2/11 | 8/11 | 28% (200) | 0.00 | 0.01 | 912 | 38% | no |
| ma_cross_trend | $-8,911 | 4/11 | 4/11 | 72% (200) | 0.00 | 0.09 | 6096 | 32% | no |

Per ETF, all years summed, vs holding $50,000 of that ETF each year:

| Strategy | SPY net | SPY hold | QQQ net | QQQ hold | IWM net | IWM hold |
|---|---|---|---|---|---|---|
| orb_placeholder | $-6,275 | $80,888 | $-9,376 | $113,950 | $-12,655 | $55,619 |
| false_break_fade | $-9,918 | $80,888 | $-14,908 | $113,950 | $-29,627 | $55,619 |
| breakout_retest | $1,285 | $80,888 | $-7,078 | $113,950 | $-9,363 | $55,619 |
| candle_at_level | $-16,476 | $80,888 | $-20,240 | $113,950 | $-23,602 | $55,619 |
| fib_pullback | $-722 | $80,888 | $2,807 | $113,950 | $119 | $55,619 |
| bollinger_third_pierce | $-1,439 | $80,888 | $-5,183 | $113,950 | $-245 | $55,619 |
| ma_cross_trend | $1,862 | $80,888 | $-7,996 | $113,950 | $-2,777 | $55,619 |

By year (net of each strategy, fresh $100,000 account):

| Year | SPY hold ($100k) | orb_placeholder | false_break_fade | breakout_retest | candle_at_level | fib_pullback | bollinger_third_pierce | ma_cross_trend |
|---|---|---|---|---|---|---|---|---|
| 2016 | $13,311 | $-6,179 | $-778 | $-1,508 | $-7,807 | $-141 | $-151 | $-7,139 |
| 2017 | $20,899 | $-3,894 | $-7,623 | $-4,757 | $-6,040 | $-2,205 | $-1,479 | $-4,363 |
| 2018 | $-5,267 | $-5,027 | $-9,878 | $-151 | $-9,210 | $166 | $357 | $8,821 |
| 2019 | $33,341 | $-2,307 | $-8,456 | $-2,642 | $-6,935 | $-5,766 | $386 | $-5,609 |
| 2020 | $17,707 | $-6,398 | $234 | $-2,233 | $-6,261 | $3,436 | $-455 | $-917 |
| 2021 | $28,218 | $2,272 | $-6,270 | $-4,208 | $-3,009 | $1,783 | $-866 | $1,010 |
| 2022 | $-18,407 | $-3,705 | $-7,530 | $6,715 | $-6,815 | $5,039 | $-1,793 | $1,941 |
| 2023 | $25,551 | $-1,717 | $397 | $655 | $-2,021 | $3,398 | $-931 | $4,017 |
| 2024 | $25,703 | $-167 | $-7,898 | $-3,417 | $-4,147 | $-2,821 | $-347 | $-4,553 |
| 2025 | $17,043 | $-1,430 | $-2,477 | $-3,063 | $-5,901 | $444 | $-164 | $-1,649 |
| 2026 | $3,676 | $246 | $-4,176 | $-548 | $-2,171 | $-1,127 | $-1,424 | $-471 |

- **false_break_fade** failed: lost money over the period ($-54,454); made money in 2 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 3 of 11 years (needs 70% and the latest); beat 25% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 42 variants (needs 0.95).
- **breakout_retest** failed: lost money over the period ($-15,156); made money in 2 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 5 of 11 years (needs 70% and the latest); beat 40% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 42 variants (needs 0.95); overfitting probability 0.32 (needs under 0.20).
- **candle_at_level** failed: lost money over the period ($-60,318); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 1 of 11 years (needs 70% and the latest); beat 12% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 42 variants (needs 0.95).
- **fib_pullback** failed: made money in 6 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 7 of 11 years (needs 70% and the latest); beat 84% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 42 variants (needs 0.95).
- **bollinger_third_pierce** failed: lost money over the period ($-6,867); made money in 2 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 8 of 11 years (needs 70% and the latest); beat 28% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 42 variants (needs 0.95).
- **ma_cross_trend** failed: lost money over the period ($-8,911); made money in 4 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 4 of 11 years (needs 70% and the latest); beat 72% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 42 variants (needs 0.95).

### sectors: total net over all years by exit set

| Strategy | current | later_breakeven | late_wide_trail | target_1.5x | target_2x | Picked |
|---|---|---|---|---|---|---|
| false_break_fade | $-98,652 (0/11) | $-97,678 (0/11) | $-92,181 (0/11) | $-94,090 (0/11) | $-92,488 (0/11) | late_wide_trail |
| breakout_retest | $-90,243 (0/11) | $-83,665 (0/11) | $-86,257 (0/11) | $-90,222 (0/11) | $-87,770 (0/11) | later_breakeven |
| candle_at_level | $-110,047 (0/11) | $-107,634 (0/11) | $-106,722 (0/11) | $-109,986 (0/11) | $-109,310 (0/11) | late_wide_trail |
| fib_pullback | $-54,715 (0/11) | $-51,016 (0/11) | $-51,178 (0/11) | $-53,743 (0/11) | $-51,633 (0/11) | later_breakeven |
| bollinger_third_pierce | $-26,329 (0/11) | $-26,071 (0/11) | $-25,974 (0/11) | $-25,543 (0/11) | $-25,581 (0/11) | target_1.5x |
| ma_cross_trend | $-92,053 (0/11) | $-88,450 (0/11) | $-85,017 (0/11) | $-90,458 (0/11) | $-85,578 (0/11) | late_wide_trail |

(In brackets: years with a profit.)

## sectors (XLK, XLF, XLE)

| Strategy | Net (all years) | Years positive | Beat placeholder | Random beaten | Deflated Sharpe | Overfit prob. | Trades | Win rate | Passed |
|---|---|---|---|---|---|---|---|---|---|
| orb_placeholder (current) | $-94,640 | 0/11 | n/a | n/a | n/a | n/a | 6273 | n/a | n/a |
| false_break_fade | $-92,181 | 0/11 | 6/11 | 25% (200) | 0.00 | 0.88 | 4884 | 25% | no |
| breakout_retest | $-83,665 | 0/11 | 8/11 | 40% (200) | 0.00 | 0.20 | 3676 | 30% | no |
| candle_at_level | $-106,722 | 0/11 | 4/11 | 0% (200) | 0.00 | 0.02 | 3919 | 25% | no |
| fib_pullback | $-51,016 | 0/11 | 11/11 | 100% (200) | 0.00 | 0.00 | 4615 | 40% | no |
| bollinger_third_pierce | $-25,543 | 0/11 | 11/11 | 2% (200) | 0.00 | 0.00 | 778 | 30% | no |
| ma_cross_trend | $-85,017 | 0/11 | 8/11 | 44% (200) | 0.00 | 0.20 | 5754 | 26% | no |

Per ETF, all years summed, vs holding $50,000 of that ETF each year:

| Strategy | XLK net | XLK hold | XLF net | XLF hold | XLE net | XLE hold |
|---|---|---|---|---|---|---|
| orb_placeholder | $-32,042 | $129,128 | $-32,119 | $61,414 | $-30,480 | $74,460 |
| false_break_fade | $-39,594 | $129,128 | $-21,381 | $61,414 | $-31,206 | $74,460 |
| breakout_retest | $-26,985 | $129,128 | $-31,285 | $61,414 | $-25,395 | $74,460 |
| candle_at_level | $-35,833 | $129,128 | $-34,065 | $61,414 | $-36,824 | $74,460 |
| fib_pullback | $-16,529 | $129,128 | $-17,201 | $61,414 | $-17,285 | $74,460 |
| bollinger_third_pierce | $-10,854 | $129,128 | $-6,401 | $61,414 | $-8,288 | $74,460 |
| ma_cross_trend | $-27,134 | $129,128 | $-23,988 | $61,414 | $-33,895 | $74,460 |

By year (net of each strategy, fresh $100,000 account):

| Year | SPY hold ($100k) | orb_placeholder | false_break_fade | breakout_retest | candle_at_level | fib_pullback | bollinger_third_pierce | ma_cross_trend |
|---|---|---|---|---|---|---|---|---|
| 2016 | $13,311 | $-10,031 | $-9,813 | $-9,167 | $-9,955 | $-7,577 | $-3,033 | $-9,776 |
| 2017 | $20,899 | $-9,955 | $-9,672 | $-10,013 | $-10,021 | $-9,024 | $-1,781 | $-9,987 |
| 2018 | $-5,267 | $-9,929 | $-10,002 | $-9,977 | $-9,914 | $-5,577 | $-2,289 | $-7,728 |
| 2019 | $33,341 | $-10,079 | $-9,846 | $-9,943 | $-10,021 | $-4,796 | $-872 | $-9,768 |
| 2020 | $17,707 | $-9,940 | $-10,050 | $-7,919 | $-7,622 | $-3,140 | $-3,159 | $-10,018 |
| 2021 | $28,218 | $-9,821 | $-9,954 | $-8,030 | $-10,028 | $-4,320 | $-1,187 | $-7,976 |
| 2022 | $-18,407 | $-6,058 | $-6,472 | $-9,522 | $-9,894 | $-1,047 | $-3,675 | $-6,653 |
| 2023 | $25,551 | $-8,242 | $-6,452 | $-4,390 | $-9,372 | $-4,142 | $-2,937 | $-5,664 |
| 2024 | $25,703 | $-7,751 | $-9,055 | $-3,782 | $-10,009 | $-5,875 | $-2,259 | $-6,349 |
| 2025 | $17,043 | $-6,970 | $-5,724 | $-6,367 | $-9,914 | $-3,114 | $-2,753 | $-5,345 |
| 2026 | $3,676 | $-5,864 | $-5,141 | $-4,556 | $-9,971 | $-2,405 | $-1,598 | $-5,755 |

- **false_break_fade** failed: lost money over the period ($-92,181); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 6 of 11 years (needs 70% and the latest); beat 25% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 42 variants (needs 0.95); overfitting probability 0.88 (needs under 0.20).
- **breakout_retest** failed: lost money over the period ($-83,665); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat 40% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 42 variants (needs 0.95).
- **candle_at_level** failed: lost money over the period ($-106,722); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 4 of 11 years (needs 70% and the latest); beat 0% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 42 variants (needs 0.95).
- **fib_pullback** failed: lost money over the period ($-51,016); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); deflated Sharpe 0.00 after 42 variants (needs 0.95).
- **bollinger_third_pierce** failed: lost money over the period ($-25,543); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat 2% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 42 variants (needs 0.95).
- **ma_cross_trend** failed: lost money over the period ($-85,017); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat 44% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 42 variants (needs 0.95).

### commodities: total net over all years by exit set

| Strategy | current | later_breakeven | late_wide_trail | target_1.5x | target_2x | Picked |
|---|---|---|---|---|---|---|
| false_break_fade | $-44,254 (0/11) | $-43,391 (0/11) | $-38,984 (0/11) | $-40,198 (0/11) | $-37,831 (0/11) | target_2x |
| breakout_retest | $-29,481 (0/11) | $-28,149 (1/11) | $-30,903 (0/11) | $-27,251 (0/11) | $-28,125 (0/11) | target_1.5x |
| candle_at_level | $-50,996 (0/11) | $-49,101 (0/11) | $-45,043 (0/11) | $-45,555 (0/11) | $-44,762 (0/11) | target_2x |
| fib_pullback | $-20,124 (0/11) | $-17,110 (1/11) | $-17,983 (0/11) | $-19,103 (0/11) | $-17,551 (1/11) | later_breakeven |
| bollinger_third_pierce | $-10,653 (0/11) | $-10,741 (0/11) | $-10,699 (0/11) | $-10,007 (0/11) | $-10,243 (0/11) | target_1.5x |
| ma_cross_trend | $-28,170 (0/11) | $-27,798 (0/11) | $-28,436 (1/11) | $-28,921 (0/11) | $-26,797 (0/11) | target_2x |

(In brackets: years with a profit.)

## commodities (UNG, GLD)

| Strategy | Net (all years) | Years positive | Beat placeholder | Random beaten | Deflated Sharpe | Overfit prob. | Trades | Win rate | Passed |
|---|---|---|---|---|---|---|---|---|---|
| orb_placeholder (current) | $-44,629 | 0/11 | n/a | n/a | n/a | n/a | 5254 | n/a | n/a |
| false_break_fade | $-37,831 | 0/11 | 6/11 | 45% (200) | 0.00 | 0.62 | 3881 | 29% | no |
| breakout_retest | $-27,251 | 0/11 | 9/11 | 41% (200) | 0.00 | 0.02 | 2592 | 34% | no |
| candle_at_level | $-44,762 | 0/11 | 5/11 | 1% (200) | 0.00 | 0.00 | 3916 | 32% | no |
| fib_pullback | $-17,110 | 1/11 | 11/11 | 94% (200) | 0.00 | 0.10 | 3330 | 43% | no |
| bollinger_third_pierce | $-10,007 | 0/11 | 11/11 | 3% (200) | 0.00 | 0.00 | 631 | 31% | no |
| ma_cross_trend | $-26,797 | 0/11 | 10/11 | 97% (200) | 0.00 | 0.41 | 4139 | 29% | no |

Per ETF, all years summed, vs holding $50,000 of that ETF each year:

| Strategy | UNG net | UNG hold | GLD net | GLD hold |
|---|---|---|---|---|
| orb_placeholder | $-10,547 | $-84,051 | $-34,082 | $68,850 |
| false_break_fade | $-5,017 | $-84,051 | $-32,815 | $68,850 |
| breakout_retest | $-5,435 | $-84,051 | $-21,816 | $68,850 |
| candle_at_level | $-10,323 | $-84,051 | $-34,439 | $68,850 |
| fib_pullback | $-3,451 | $-84,051 | $-13,659 | $68,850 |
| bollinger_third_pierce | $-4,251 | $-84,051 | $-5,756 | $68,850 |
| ma_cross_trend | $-4,234 | $-84,051 | $-22,563 | $68,850 |

By year (net of each strategy, fresh $100,000 account):

| Year | SPY hold ($100k) | orb_placeholder | false_break_fade | breakout_retest | candle_at_level | fib_pullback | bollinger_third_pierce | ma_cross_trend |
|---|---|---|---|---|---|---|---|---|
| 2016 | $13,311 | $-3,847 | $-4,236 | $-2,726 | $-3,182 | $-2,701 | $-404 | $-3,235 |
| 2017 | $20,899 | $-4,427 | $-4,521 | $-3,357 | $-5,746 | $-2,129 | $-1,090 | $-2,516 |
| 2018 | $-5,267 | $-8,527 | $-3,944 | $-4,735 | $-3,350 | $-2,267 | $-1,122 | $-3,617 |
| 2019 | $33,341 | $-4,893 | $-3,291 | $-568 | $-5,303 | $-1,705 | $-645 | $-2,534 |
| 2020 | $17,707 | $-1,360 | $-3,049 | $-2,245 | $-4,126 | $-381 | $-350 | $-4,086 |
| 2021 | $28,218 | $-4,323 | $-2,386 | $-2,059 | $-2,950 | $-926 | $-1,134 | $-3,281 |
| 2022 | $-18,407 | $-2,167 | $-4,164 | $-2,917 | $-3,963 | $-988 | $-1,356 | $-40 |
| 2023 | $25,551 | $-4,422 | $-2,885 | $-2,452 | $-3,386 | $-2,258 | $-984 | $-2,687 |
| 2024 | $25,703 | $-4,841 | $-3,712 | $-1,773 | $-4,160 | $-1,606 | $-647 | $-3,367 |
| 2025 | $17,043 | $-2,228 | $-2,044 | $-1,129 | $-3,747 | $-2,156 | $-961 | $-432 |
| 2026 | $3,676 | $-3,595 | $-3,601 | $-3,291 | $-4,850 | $9 | $-1,313 | $-1,001 |

- **false_break_fade** failed: lost money over the period ($-37,831); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 6 of 11 years (needs 70% and the latest); beat 45% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 42 variants (needs 0.95); overfitting probability 0.62 (needs under 0.20).
- **breakout_retest** failed: lost money over the period ($-27,251); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat 41% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 42 variants (needs 0.95).
- **candle_at_level** failed: lost money over the period ($-44,762); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat the current settings in 5 of 11 years (needs 70% and the latest); beat 1% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 42 variants (needs 0.95).
- **fib_pullback** failed: lost money over the period ($-17,110); made money in 1 of 11 years (needs 70% and the latest); beat 94% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 42 variants (needs 0.95).
- **bollinger_third_pierce** failed: lost money over the period ($-10,007); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); beat 3% of random-entry runs (needs 95%); deflated Sharpe 0.00 after 42 variants (needs 0.95).
- **ma_cross_trend** failed: lost money over the period ($-26,797); made money in 0 of 11 years, lost in the latest year (needs 70% and the latest); deflated Sharpe 0.00 after 42 variants (needs 0.95); overfitting probability 0.41 (needs under 0.20).

