# Independent reviewer scripts

Each reviewer has a folder here with a `run.py` that the "review run" workflow runs inside GitHub:

    python -I reviews/<reviewer>/run.py --data <dir> --out <dir>

`<data>` holds `5min/<ETF>/<YEAR>.csv` (and `1min/<ETF>/<YEAR>.csv` for SPY, QQQ, IWM): columns
ts (ISO time of the bar's start, with offset), symbol, open, high, low, close, volume; regular hours,
adjusted. The script gets no credentials and no network use is expected. Only small .md, .json and
.csv files written to `<out>` are kept, in knowledge-base/research/reviews/<reviewer>/.
Scripts use the Python standard library only.
