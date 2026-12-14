"""Our own strategy research (Nil, Dec 14 2026: "We should be able to build our own strategies").

Method agreed with Nil:

1. Tag the 5-minute history since 2016 with events defined *before* looking at prices: scheduled
   releases (FOMC, CPI, jobs, EIA gas storage, Baker Hughes, big-company earnings), calendar days
   (options expiry, turn of month), public filings (insider buying), and price shocks with no
   scheduled cause. Each source is used only from the moment it was public.
2. Look for patterns that repeat around the same kind of event (``hypotheses.py``), each written
   down before the scan runs.
3. The last two years are a locked vault (``vault.py``): every scan and every design step reads
   only the years before it, and every test is logged so the luck checks tighten as tests pile up.
4. A candidate must pass the strategy lab's ladder on the design years, then gets exactly one run
   on the vault. Passing means shadow lane, then paper on Nil's signature.
"""
