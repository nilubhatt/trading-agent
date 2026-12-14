# Trading desk (web app and phone app)

A dark, multi-window dashboard for watching the agent live and placing your own orders, on the
Alpaca **paper** account only. It runs as one Lambda (`DeskFunction`) with its own web address,
works in any desktop browser and installs on an Android phone as an app.

## What it shows

Pick a layout at the top (Full desk, Trading, Charts wall, Agent watch). Every panel has a ⧉
button that opens it in its own window, so you can spread views over several monitors; all windows
share one live feed and one sign-in, and picking an ETF in one window moves the charts in the others.

| View | What's in it |
| --- | --- |
| Watchlist | last price, change, bid/ask, regime, whether the ETF is moving enough, whether desk orders are on |
| Positions | the agent's open trades with entry, stop, open P&L and risk; Hold, Exit when… and Close |
| Chart / All charts | candles from 1-minute to daily in New York time, with entry, stop, VWAP, your working order levels and today's trades marked |
| Order ticket | buy or sell now or at a price, with stop, take-profit and a share cap; an estimate of size and risk before you send |
| Risk limits | 1% daily loss and 10% drawdown gauges, positions and trades against their caps, open risk, the pause switch |
| Agent decisions | every signal the agent took or blocked and why; tap a row for the full record |
| Trades today | closed trades with P&L; tap one for its entry inputs, sizing, stop moves and exit |
| Log | your desk orders' history, alerts and the runner's log |

`/?demo=1` shows the screens with made-up numbers and cannot send anything.

## How your orders are carried out

The desk only records an order (a file in `signals/desk/<day>/`). The live runner (TickFunction)
carries it out each minute, and the desk asks it for an extra pass as soon as you send one. Entries
go through the engine and the **same risk gate and guardrails** as the agent's trades: the risk
budget per trade, the 1% daily stop, the 10% drawdown halt, the position and trade caps, no new
entries late in the day and flat by 15:55 ET. The agent's sit-out and trend filters are skipped for
your orders, because those are its judgement, not limits. A price level fires as a market order
once the price trades there, so expect the fill a little past your level.

Every manual trade, close and pause is logged as a manual override for the Discipline check and the
evening report. The desk cannot change signed settings, the rulebook, or reset a halt.

## One-time setup (Nil)

1. **Deploy** (done from the repo's GitHub Actions). The stack output **DeskUrl** is the address.
2. **Google sign-in client** (free). In Google Cloud Console, in any project:
   - Google Auth Platform → Branding: app name "Trading Desk", your email as support email.
   - Audience: External, leave it in Testing, and add your Gmail as a test user.
   - Clients → Create client → **Web application**. Under **Authorized JavaScript origins** add the
     DeskUrl without the trailing slash (for example `https://abc123.lambda-url.us-east-2.on.aws`).
     No redirect URI is needed. Copy the **Client ID** (there is no secret to keep).
3. **Tell the desk which client and which account** (on your laptop):

   ```
   aws ssm put-parameter --region us-east-2 --type String \
     --name /trading-desk/google-client-id --value "PASTE-CLIENT-ID"
   aws ssm put-parameter --region us-east-2 --type SecureString \
     --name /trading-desk/allowed-emails --value "you@gmail.com"
   ```

   The desk picks these up within a minute; no redeploy. More than one account: separate with commas.
4. **Turn on desk entries** (off by default; only you can do this). Closes, exit levels and holds
   work without it.

   ```
   cd ~/ta && git pull && PYTHONPATH=src python3 -m trading_agent sign-params --s3 --who nil \
     --enable groups.equity_index.strategies.manual \
     --enable groups.sectors.strategies.manual \
     --enable groups.commodities.strategies.manual
   ```

   Leave out a group to keep desk entries off there; `--disable` turns one off again.
5. **Phone:** open the DeskUrl in Chrome on the Pixel, sign in, then ⋮ → **Add to Home screen** →
   Install. It opens full screen with tabs at the bottom.

## Security

- Google sign-in (ID token checked against Google's keys, your client id and the allow-list), then a
  12-hour desk session; only a hash of the session is stored.
- Strict content security policy; no page text is ever treated as code.
- The desk Lambda can read the runner's state but not write it, can write only desk order files, the
  override log and the pause switch, and uses Alpaca's read calls only.
