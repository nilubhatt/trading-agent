# Adding a strategy (for example from course notes)

The real strategies will come from the course and book notes. Each becomes one small module.

1. **Write the rules down first** in `knowledge-base/strategies/<name>/README.md`: the idea,
   its source (course lesson or book chapter), entry, initial stop, what makes the setup
   invalid, and which settings are worth tuning. If a rule cannot be stated precisely it
   cannot be tested; note the open questions instead of guessing.
2. **Create** `src/trading_agent/strategies/<name>.py`:

   ```python
   from ..models import Side, Signal
   from ..params import ParamSpec
   from .base import BarContext, Strategy
   from .registry import register

   @register
   class MySetup(Strategy):
       name = "my_setup"
       summary = "One line in plain words"
       source = "Brooks Trading Course, lesson 12"
       param_space = {"stop_atr_mult": ParamSpec(1.5, 0.5, 4.0, help="Initial stop in ATRs")}

       def start_day(self):
           ...  # reset per-day state

       def on_bar(self, ctx: BarContext) -> Signal | None:
           # update your own state on every bar, then:
           if not ctx.entries_allowed:
               return None
           if <entry condition>:
               return Signal(ctx.symbol, Side.LONG, stop_price, "why, in words", self.name)
           return None

       def setup_valid(self, trade, ctx) -> bool:
           return True  # False closes the trade early
   ```

3. **Register** it by importing it in `src/trading_agent/strategies/__init__.py`.
4. **Add it to a group** in `params.DEFAULT_GROUPS` (or a group's `strategies` in
   `config/params.json`), disabled, and backtest it on that group:
   `python -m trading_agent backtest --group equity_index`.
5. **Approve it.** A strategy trades only when it is enabled and approved. Either the nightly
   review proposes enabling it and the validator's test passes, or Nil signs it on:
   `trading-agent sign-params --s3 --who nil --approve groups.<group>.strategies.<name>`.
   It goes live after Nil deploys the code with `sam deploy`.
6. **Add a test** in `tests/` for its entry and exit rules on hand-made bars.

What a strategy cannot do, by design: size positions, place orders, move stops past the
breakeven/trail rules, trade after 15:55 ET, or touch the guardrails. The engine owns all of that,
so a new strategy cannot break the risk rules.

Swing setups (multi-day) do not fit "flat by the close" as written; adapting them (for
example using the setup on intraday bars) is a decision to make with Nil per strategy.
