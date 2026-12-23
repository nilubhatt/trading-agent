# Overnight hold, before the locked-years run: never sell at the open on 2016-2024, and a dry run on 2024 (2026-12-23)

Design years 2016-2024; 2025-2026 locked. $5,000 a fund in SPY, QQQ and IWM.

Fresh count after this run: 16 (old count on record: 3554).

| Version | Net | $ a year | Years up | Worst drop | Sharpe | Nights over 1% | 10% stop | With the pair: $ a year | Worst drop | Days over 1% |
|---|---|---|---|---|---|---|---|---|---|---|
| MAIN sell at the open (judged) | $11,416 | $1,268 | 8/9 | -$1,424 | 1.33 | 0 | never | $2,732 | -$1,360 | 0 |
| Never sell at the open (out at 15:55) | $8,817 | $980 | 6/9 | -$2,692 | 0.63 | 0 | never | $2,444 | -$2,078 | 0 |

Five worst nights: MAIN sell at the open (judged): 2020-02-24 -$494, 2024-08-05 -$436, 2020-09-08 -$359, 2024-02-13 -$318, 2024-08-02 -$312; Never sell at the open (out at 15:55): 2020-09-03 -$616, 2018-02-05 -$558, 2020-10-28 -$517, 2020-02-24 -$494, 2020-02-25 -$465

## Dry run of the vault code on 2024

Design runs' own 2024: {'base': 3014.59, 'CR1': 2932.01, 'CR2': 3075.26, 'NOSELL': 1570.18}
Vault code on 2024: {'base': 3014.57, 'CR1': 2931.98, 'CR2': 3075.23, 'NOSELL': 1570.2}
Match: YES
