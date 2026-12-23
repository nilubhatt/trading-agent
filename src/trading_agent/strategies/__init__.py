"""Strategies. Importing this package registers every strategy module listed below.

To add a strategy: create a module here, subclass ``Strategy``, decorate it with
``@register``, and import it below. See docs/ADDING_A_STRATEGY.md.
"""

from . import registry  # noqa: F401
from .base import BarContext, Strategy  # noqa: F401

# --- strategy modules (import = register) ---
from . import orb_placeholder  # noqa: F401,E402
from . import tradingview  # noqa: F401,E402
from . import manual  # noqa: F401,E402  (Nil's trading-desk orders, off until he signs it on)
from . import overnight_hold  # noqa: F401,E402  (off until the guardrail exception exists and Nil signs it on)
from . import course  # noqa: F401,E402  (course-derived setups, all off by default)
from . import own  # noqa: F401,E402  (our own research strategies, all off by default)
from . import climax_range  # noqa: F401,E402  (paper-learning only, off until Nil signs it on)
from . import trend_day  # noqa: F401,E402  (trend-day pullback, Dec 17 2026; off, history test first)
from . import trend_repeat  # noqa: F401,E402  (trend-day repeat 0.1% targets, Dec 18 2026; off, history test first)
from . import early_extreme  # noqa: F401,E402  (senior expert candidate 1, Dec 18 2026; off, history test first)
from . import noise_band  # noqa: F401,E402  (senior expert candidate 2, Dec 18 2026; off, history test first)
from . import late_range  # noqa: F401,E402  (senior expert candidate 5, Dec 18 2026; off, history test first)
from . import gap_ema  # noqa: F401,E402  (senior expert candidate 3, Dec 18 2026; off, history test first)
from . import h2_trend  # noqa: F401,E402  (senior expert candidate 4, Dec 18 2026; off, history test first)
from . import ema60_double, tr_open_edge, late_trend_trap, half_pullback, final_flag_fail, open_bounce_late, open_fade_late  # noqa: F401,E402  (senior expert's Dec 21 list, ranks 1-7; off, history test first)
from . import qqq_pair  # noqa: F401,E402  (QQQ pair, Dec 22 2026: failed the luck checks; paper only once Nil signs it on)
