# Strategies on past data, 2026-12-14

Exit rules: late_wide_trail (breakeven from $200, then a trail 3 ATRs behind the best price).

Period: 2016-01-04 to 2024-12-31. Alpaca SIP 5-minute bars, regular hours, after spread, slippage and fees. Each year is a fresh $100,000 account with the real engine, risk gate, sit-out rule and the 1% / 10% stops. Each strategy runs alone on its group.

## Verdict

- **No strategy passed every test.** None is ready to paper trade on these results.

A pass needs: money made over the period and in at least 70% of years including the latest; beating the current settings (the placeholder) the same way; beating 95% of random-entry runs with the same exits; deflated Sharpe at least 0.95; overfitting probability under 0.20; every trade invariant and replay check holding.

## equity_index (SPY, QQQ, IWM)

| Strategy | Net (all years) | Years positive | Beat placeholder | Random beaten | Deflated Sharpe | Overfit prob. | Trades | Win rate | Passed |
|---|---|---|---|---|---|---|---|---|---|
| orb_placeholder (current) | $-27,122 | 1/9 | n/a | n/a | n/a | n/a | 6401 | n/a | n/a |
| fib_pullback_trend | $1,089 | 5/9 | 7/9 | 71% (200) | 0.53 | 0.49 | 1662 | 45% | no |

Per ETF, all years summed, vs holding $50,000 of that ETF each year:

| Strategy | SPY net | SPY hold | QQQ net | QQQ hold | IWM net | IWM hold |
|---|---|---|---|---|---|---|
| orb_placeholder | $-7,673 | $70,528 | $-7,709 | $102,117 | $-11,739 | $46,274 |
| fib_pullback_trend | $354 | $70,528 | $1,040 | $102,117 | $-305 | $46,274 |

By year (net of each strategy, fresh $100,000 account):

| Year | SPY hold ($100k) | orb_placeholder | fib_pullback_trend |
|---|---|---|---|
| 2016 | $13,311 | $-6,179 | $297 |
| 2017 | $20,899 | $-3,894 | $-850 |
| 2018 | $-5,267 | $-5,027 | $233 |
| 2019 | $33,341 | $-2,307 | $-3,231 |
| 2020 | $17,707 | $-6,398 | $-737 |
| 2021 | $28,218 | $2,272 | $2,313 |
| 2022 | $-18,407 | $-3,705 | $3,520 |
| 2023 | $25,551 | $-1,717 | $2,097 |
| 2024 | $25,703 | $-167 | $-2,553 |

- **fib_pullback_trend** failed: made money in 5 of 9 years, lost in the latest year (needs 70% and the latest); beat the current settings in 7 of 9 years (needs 70% and the latest); beat 71% of random-entry runs (needs 95%); deflated Sharpe 0.53 after 3 variants (needs 0.95); overfitting probability 0.49 (needs under 0.20).

## sectors (XLK, XLF, XLE)

| Strategy | Net (all years) | Years positive | Beat placeholder | Random beaten | Deflated Sharpe | Overfit prob. | Trades | Win rate | Passed |
|---|---|---|---|---|---|---|---|---|---|
| orb_placeholder (current) | $-81,805 | 0/9 | n/a | n/a | n/a | n/a | 4946 | n/a | n/a |
| fib_pullback_trend | $-14,832 | 1/9 | 9/9 | 98% (200) | 0.00 | 0.51 | 1641 | 41% | no |

Per ETF, all years summed, vs holding $50,000 of that ETF each year:

| Strategy | XLK net | XLK hold | XLF net | XLF hold | XLE net | XLE hold |
|---|---|---|---|---|---|---|
| orb_placeholder | $-26,724 | $113,544 | $-28,086 | $54,121 | $-26,996 | $53,877 |
| fib_pullback_trend | $-4,354 | $113,544 | $-4,062 | $54,121 | $-6,416 | $53,877 |

By year (net of each strategy, fresh $100,000 account):

| Year | SPY hold ($100k) | orb_placeholder | fib_pullback_trend |
|---|---|---|---|
| 2016 | $13,311 | $-10,031 | $-3,467 |
| 2017 | $20,899 | $-9,955 | $-3,677 |
| 2018 | $-5,267 | $-9,929 | $-2,781 |
| 2019 | $33,341 | $-10,079 | $-2,874 |
| 2020 | $17,707 | $-9,940 | $-988 |
| 2021 | $28,218 | $-9,821 | $-526 |
| 2022 | $-18,407 | $-6,058 | $2,104 |
| 2023 | $25,551 | $-8,242 | $-1,248 |
| 2024 | $25,703 | $-7,751 | $-1,374 |

- **fib_pullback_trend** failed: lost money over the period ($-14,832); made money in 1 of 9 years, lost in the latest year (needs 70% and the latest); deflated Sharpe 0.00 after 3 variants (needs 0.95); overfitting probability 0.51 (needs under 0.20).

## commodities (UNG, GLD)

| Strategy | Net (all years) | Years positive | Beat placeholder | Random beaten | Deflated Sharpe | Overfit prob. | Trades | Win rate | Passed |
|---|---|---|---|---|---|---|---|---|---|
| orb_placeholder (current) | $-38,806 | 0/9 | n/a | n/a | n/a | n/a | 4317 | n/a | n/a |
| fib_pullback_trend | $-4,834 | 1/9 | 9/9 | 93% (200) | 0.02 | 0.41 | 1174 | 44% | no |

Per ETF, all years summed, vs holding $50,000 of that ETF each year:

| Strategy | UNG net | UNG hold | GLD net | GLD hold |
|---|---|---|---|---|
| orb_placeholder | $-6,234 | $-66,898 | $-32,573 | $45,292 |
| fib_pullback_trend | $-2,369 | $-66,898 | $-2,465 | $45,292 |

By year (net of each strategy, fresh $100,000 account):

| Year | SPY hold ($100k) | orb_placeholder | fib_pullback_trend |
|---|---|---|---|
| 2016 | $13,311 | $-3,847 | $-2,011 |
| 2017 | $20,899 | $-4,427 | $-410 |
| 2018 | $-5,267 | $-8,527 | $-1,358 |
| 2019 | $33,341 | $-4,893 | $-438 |
| 2020 | $17,707 | $-1,360 | $-216 |
| 2021 | $28,218 | $-4,323 | $634 |
| 2022 | $-18,407 | $-2,167 | $-45 |
| 2023 | $25,551 | $-4,422 | $-269 |
| 2024 | $25,703 | $-4,841 | $-721 |

- **fib_pullback_trend** failed: lost money over the period ($-4,834); made money in 1 of 9 years, lost in the latest year (needs 70% and the latest); beat 93% of random-entry runs (needs 95%); deflated Sharpe 0.02 after 3 variants (needs 0.95); overfitting probability 0.41 (needs under 0.20).

