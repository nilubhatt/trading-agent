# Politicians and big funds, part 1: insider filings (written Dec 14, before the data was fetched)

Nil's ask (Dec 14): "look at the filings if key politicians and hedge fund billionaires... They give
out what's cooking". Code: src/trading_agent/research/filings.py (ids I1-I5), tags built in
research/calendar.py. Data: SEC insider transaction data sets (Form 4, open-market purchases P and
sales S), downloaded quarterly; each filing is used only from the session after its filing day.

| Id | Rule (all ETFs, long 09:35 to 15:55; the scan also tests the short side) |
|---|---|
| I1 | companies with insider purchases on the last filing day in the top fifth of the trailing 250 filing days |
| I2 | the same count in the bottom fifth |
| I3 | insider dollars bought / (bought + sold) over the last 5 filing days in the top fifth of the trailing 250 |
| I4 | that ratio in the bottom fifth |
| I5 | buying spree: mean companies buying over the last 5 filing days >= 2x the median of the 60 before |

Expectation written down first: published work on aggregate insider buying finds an effect over weeks
and months, not within one session, and we stay flat by the close. A weak or no result is likely; a
multi-day version would need Nil's decision because flat-by-close is his rule.

Not used for intraday: fund holdings (13F) arrive up to 45 days after each quarter. Members of
Congress: Quiver Quant (Nil's one-month trial) once its key is stored; disclosure can lag the trade by
up to 45 days, so the report date (not the trade date) is the first day we may use it.
