"""Command line entry point: ``python -m trading_agent <command>`` (or ``trading-agent``)."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from . import params as params_mod
from .backtest import data
from .backtest.metrics import format_summary, summarize
from .backtest.simulator import run_backtest
from .storage import LocalFileStore

REPO = Path(__file__).resolve().parents[2]


def cmd_backtest(a) -> int:
    params = params_mod.load(a.params)
    if a.synthetic:
        from .backtest.synthetic import generate
        from .universe import UNIVERSE
        bars = generate(UNIVERSE, date.fromisoformat(a.start or "2026-01-05"), a.days, seed=a.seed)
        print("SYNTHETIC DATA: this proves the pipeline runs; it says nothing about real markets.\n")
    else:
        bars = data.load_dir(a.data, a.start, a.end)
        if a.resample > 1:
            bars = data.resample(bars, a.resample)
    if not bars:
        print(f"No bars found in {a.data}. Add data (AWS end-of-day job) or use --synthetic.")
        return 1
    symbols = None
    if a.group:
        from .universe import GROUPS
        symbols = list(GROUPS[a.group])
    elif a.symbols:
        symbols = a.symbols.split(",")
    res = run_backtest(bars, params, symbols=symbols)
    s = summarize(res)
    print(format_summary(s))
    if a.json:
        print(json.dumps(s, indent=1))
    return 0


def cmd_params(a) -> int:
    if a.action == "init":
        return cmd_params_init(a)
    p = params_mod.load(a.params)
    if a.action == "show":
        print(params_mod.dumps(p))
    elif a.action == "paths":
        for path in params_mod.allowed_paths():
            spec = params_mod.spec_for(path)
            print(f"{path:55} = {json.dumps(params_mod.get_path(p, path)):10} {spec.help}")
    elif a.action == "validate":
        params_mod.validate(p)
        print("params OK")
    return 0


def cmd_params_init(a) -> int:
    path = Path(a.params)
    if path.exists() and not a.force:
        print(f"{path} exists; use --force to overwrite it with the defaults")
        return 1
    path.write_text(params_mod.dumps(params_mod.default_params()))
    print(f"wrote defaults to {path} (unsigned; sign with `trading-agent sign-params`)")
    return 0


def _store(a):
    if getattr(a, "s3", False):
        from .storage import S3FileStore
        a.bucket = _bucket(a)
        return S3FileStore(a.bucket)
    return LocalFileStore(a.repo)


def _bucket(a) -> str:
    """The state bucket: --bucket, $STATE_BUCKET, or the name the SAM template gives it in the
    caller's own AWS account."""
    import os
    bucket = getattr(a, "bucket", None) or os.environ.get("STATE_BUCKET")
    if not bucket:
        import boto3
        acct = boto3.client("sts", region_name="us-east-2").get_caller_identity()["Account"]
        bucket = f"trading-agent-{acct}-state"
    return bucket


def cmd_review(a) -> int:
    from .review import orchestrator, validator

    files = _store(a)
    if a.action == "prepare":
        facts = orchestrator.prepare(files, a.day)
        print(f"wrote review/inbox/{a.day}/facts.json ({len(facts['metrics'])} metrics) and packet.md")
    elif a.action == "agents":
        from .review.reviewers.api import ClaudeApiAgents
        orchestrator.run_agents(files, a.day, ClaudeApiAgents())
        print(f"agents wrote analysis.json, proposals.json, critiques.json in review/inbox/{a.day}/")
    elif a.action == "prompt":
        # the exact input one in-channel subagent gets: same text the API version sends
        from .review import roles
        if not a.role:
            print("--role is required for prompt")
            return 1
        box = orchestrator.inbox(a.day)
        packet = files.read(f"{box}/{'learning-packet.md' if a.role == 'learner' else 'packet.md'}")
        if not packet:
            print(f"no packet for {a.day}")
            return 1
        def _j(name):
            t = files.read(f"{box}/{name}")
            return json.loads(t) if t else None
        print(roles.prompt_for(a.role, packet, analysis=_j("analysis.json"), proposals=_j("proposals.json")))
    elif a.action == "check":
        if not a.role:
            print("--role is required for check")
            return 1
        v = orchestrator.check_agent_file(files, a.day, a.role, who=a.who)
        print(f"{a.role} file OK: " + json.dumps(v)[:300])
    elif a.action == "validate":
        out = validator.validate_day(files, a.day)
        print(json.dumps(out, indent=1, default=str))
    return 0


def _signing_key(a) -> str:
    import os
    if os.environ.get("PARAMS_SIGNING_KEY"):
        return os.environ["PARAMS_SIGNING_KEY"]
    import boto3  # uses the AWS credentials of whoever runs this (Nil), never stored here
    return boto3.client("ssm", region_name=a.region).get_parameter(
        Name=a.ssm_param, WithDecryption=True)["Parameter"]["Value"].strip()


def cmd_sign_params(a) -> int:
    """HUMAN USE: sign a settings file so the live runner will trade it."""
    from . import signing
    files = _store(a)
    text = Path(a.params).read_text() if a.params else files.read(signing.PARAMS_PATH)
    if not text:
        print("no settings file to sign")
        return 1
    params = params_mod.merged(json.loads(text))
    if a.approve:
        params = params_mod.approve(params, a.approve, f"human:{a.who}", date.today().isoformat())
    for path in a.enable or []:
        params = params_mod.enable_by_human(params, path, True, a.who, date.today().isoformat())
    for path in a.disable or []:
        params = params_mod.enable_by_human(params, path, False, a.who, date.today().isoformat())
    for item in a.set or []:
        path, eq, raw = item.partition("=")
        if not eq or not path.strip() or not raw.strip():
            print(f"--set needs PATH=VALUE, got {item!r}")
            return 2
        try:
            value = json.loads(raw)
        except ValueError:
            value = raw
        try:
            params = params_mod.set_by_human(params, path.strip(), value)
        except (KeyError, ValueError) as e:
            print(f"cannot set {path.strip()}: {e}")
            return 2
    if a.dry_run:   # show what would change; sign nothing
        before = params_mod.merged(json.loads(text))

        def flat(d, pre=""):
            out = {}
            for k, v in d.items():
                if isinstance(v, dict):
                    out.update(flat(v, f"{pre}{k}."))
                else:
                    out[f"{pre}{k}"] = v
            return out
        fb, fa = flat(before), flat(params)
        for k in sorted(set(fb) | set(fa)):
            if fb.get(k) != fa.get(k) and not k.endswith(".approval.on"):
                print(f"{k}: {fb.get(k)!r} -> {fa.get(k)!r}")
        print(f"dry run: nothing signed (would be v{params['version']})")
        return 0
    signing.write_signed(files, params, f"human:{a.who}", f"Settings v{params['version']} signed by {a.who}",
                         key=_signing_key(a))
    from .review import discipline
    discipline.log_override(files, "sign-params", a.who, f"signed settings v{params['version']}",
                            {"approve": a.approve, "enable": a.enable or [], "disable": a.disable or [],
                             "set": a.set or []})
    where = f"s3://{a.bucket or 'STATE_BUCKET'}/repo/" if a.s3 else a.repo
    print(f"signed settings v{params['version']} as {a.who} and wrote them to {where}")
    return 0


def cmd_sign_rulebook(a) -> int:
    """HUMAN USE: sign a rule table (rows can only restrict what the signed settings allow)."""
    from . import rulebook, signing
    files = _store(a)
    text = Path(a.rulebook).read_text() if a.rulebook else files.read(rulebook.RULEBOOK_PATH)
    if not text:
        print("no rule table to sign")
        return 1
    key = _signing_key(a)
    params, note = signing.read_verified(files, key=key)
    if params is None:
        print(f"the live settings are not signed ({note}); sign them first")
        return 1
    rb = json.loads(text)
    try:
        rulebook.validate(rb, params)
    except ValueError as e:
        print(f"rule table refused: {e}")
        return 1
    rulebook.write_signed(files, rb, params, f"human:{a.who}", f"Rule table v{rb['version']} signed by {a.who}", key=key)
    from .review import discipline
    discipline.log_override(files, "sign-rulebook", a.who, f"signed rule table v{rb['version']}", {})
    print(f"signed rule table v{rb['version']} as {a.who}")
    return 0


def cmd_report(a) -> int:
    from .report import daily

    files = _store(a)
    rep = daily.build(files, a.day)
    path = daily.save(files, a.day, rep)
    print(rep["text"])
    print(f"saved {path}")
    return 0


def cmd_reset_halt(a) -> int:
    if a.confirm != "I-UNDERSTAND":
        print("This clears the 10% drawdown halt. Re-run with --confirm I-UNDERSTAND. Human use only.")
        return 1
    from .live.state import LocalStateStore, S3StateStore
    store = S3StateStore(_bucket(a)) if a.s3 else LocalStateStore(a.state)
    state = store.load()
    if not state or "guard" not in state:
        print("no state found")
        return 1
    from .guardrails import RiskGuard
    RiskGuard(state["guard"]).reset_halt(a.equity, who=a.who)
    store.save(state)
    try:
        from .review import discipline
        discipline.log_override(_store(a), "reset-halt", a.who, f"cleared the drawdown halt at equity {a.equity}")
    except Exception as e:
        print(f"halt cleared, but the override log could not be written: {e}")
        return 0
    print("halt cleared")
    return 0


def cmd_pause(a) -> int:
    from .review import discipline
    files = _store(a)
    if a.cmd == "pause":
        discipline.set_pause(files, True, a.who, a.reason or "")
        print("paused: no new trades until `trading-agent resume`; open trades keep their stops and still close by the end of the day")
    else:
        discipline.set_pause(files, False, a.who, a.reason or "")
        print("resumed: new trades allowed again")
    return 0


def cmd_override(a) -> int:
    from .review import discipline
    rec = discipline.log_override(_store(a), a.kind, a.who, a.note or "",
                                  {"symbol": a.symbol} if a.symbol else None)
    print(f"logged {rec['kind']} by {rec['who']} for {rec['day']}")
    return 0


def cmd_discipline(a) -> int:
    from .review import discipline
    from .review.validator import current_params
    files = _store(a)
    audit = discipline.audit_day(files, a.day, current_params(files))
    print("\n".join(discipline.summary_lines(audit)))
    return 0


def cmd_sme(a) -> int:
    """Knowledge SMEs: the analyst catalogs the knowledge base, the senior expert ranks what to test.
    Uses the Claude API (key from the environment only). Never trades, never touches settings."""
    import json as _json
    from .knowledge import sme
    from .review.reviewers.api import ClaudeApiAgents

    files = _store(a)
    analyst, senior = ClaudeApiAgents(effort="medium"), ClaudeApiAgents(effort="high")

    def call(role, prompt, schema):
        return (senior if role == "kb_senior" else analyst)(role, prompt, schema)

    if a.action == "status":
        idx = sme._load_index(files)
        print(_json.dumps({"sources": len(sme.list_sources(files)), "pending": len(sme.pending_sources(files, idx)),
                           "cataloged": len(idx.get("sources", {})), "senior": idx.get("senior", {})}, indent=1))
        return 0
    if a.action == "analyst":
        out = sme.run_analyst(files, call, budget_s=a.budget)
    elif a.action == "senior":
        out = sme.run_senior(files, call, force=a.force)
    elif a.action == "dataset":
        from .knowledge import dataset
        out = dataset.build(files)
    else:
        out = sme.run(files, call, budget_s=a.budget)
    print(_json.dumps(out, indent=1, default=str))
    return 0


def cmd_research(a) -> int:
    """Our own strategy research: fetch public event sources, or scan the design years for
    patterns (GitHub Actions "pattern research"). Never trades. Only the "vault" action (its own
    workflow, vault-run.yml) reads the locked years, once per lead."""
    import json as _json
    from .research import scan as rs
    from .research import sources, vault
    from .storage import LocalFileStore
    files = LocalFileStore(a.root)
    if a.action == "events":
        print(_json.dumps(sources.fetch_all(files, a.only.split(",") if a.only else None), indent=1))
        return 0
    from . import history
    from .universe import GROUPS
    if a.action == "vault":
        # the ONE run on the locked years for leads that passed every design check (own workflow,
        # vault-run.yml); each lead is logged before any result, and a second run is refused
        from .research import final_exam as fe
        leads = [x for x in a.rules.split(",") if x]
        if any(x.startswith("ONHB|") for x in leads):
            # weekend/holiday split of the overnight hold's one run (same trades, reporting only)
            from .research import overnight_vault as ovt
            bars = [b for b in history.load(files, ["IWM", "QQQ", "SPY"], 2023, None)
                    if b.ts.date().isoformat() >= ovt.LOOKBACK_FROM]
            res = ovt.breakdown(bars, files)
            stamp = date.today().isoformat()
            out = f"knowledge-base/research/patterns/vault-overnight-hold-weekends-{stamp}.json"
            files.write(out, _json.dumps(res, indent=1, default=str), "Vault breakdown")
            print(_json.dumps(res, indent=1, default=str))
            return 0
        if any(x.startswith("ONH|") for x in leads):
            # the overnight hold's one run (plan: knowledge-base/research/patterns/vault-plan-overnight-hold.md)
            from .research import overnight_vault as ovt
            bars = [b for b in history.load(files, ["IWM", "QQQ", "SPY"], 2023, None)
                    if b.ts.date().isoformat() >= ovt.LOOKBACK_FROM]
            print(f"{len(bars)} bars loaded (look-back from {ovt.LOOKBACK_FROM}, trades {ovt.START} to {ovt.END})")
            raw = files.read("config/params.json")
            if raw:
                base = _json.loads(raw)
            else:
                from . import params as _pm
                base = _pm.default_params()
            stamp = date.today().isoformat()
            res = ovt.run(bars, files, base)
            md = ovt.report(res, stamp)
            out = f"knowledge-base/research/patterns/vault-overnight-hold-{stamp}"
            files.write(out + ".md", md, "Vault run")
            files.write(out + ".json", _json.dumps(res, indent=1, default=str), "Vault run")
            print(md)
            return 0
        if any(x.startswith("QQP|") for x in leads):
            # the QQQ pair's one run (plan: knowledge-base/research/patterns/vault-plan-qqq-pair.md);
            # BENCH|SPY only brings SPY in for the buy-and-hold comparison
            from .research import qqq_pair_vault as qv
            vsyms = sorted({x.split("|")[1] for x in leads})
            bars = [b for b in history.load(files, vsyms, vault.DESIGN_LAST_YEAR, None)
                    if b.ts.date().isoformat() >= f"{vault.DESIGN_LAST_YEAR}-10-01"]
            print(f"{len(bars)} bars loaded (look-back from Oct {vault.DESIGN_LAST_YEAR}, trades {qv.START} to {qv.END})")
            raw = files.read("config/params.json")
            if raw:
                base = _json.loads(raw)
            else:
                from . import params as _pm
                base = _pm.default_params()
            stamp = date.today().isoformat()
            res = qv.run(bars, files, base)
            md = qv.report(res, stamp)
            out = f"knowledge-base/research/patterns/vault-qqq-pair-{stamp}"
            files.write(out + ".md", md, "Vault run")
            files.write(out + ".json", _json.dumps(res, indent=1, default=str), "Vault run")
            print(md)
            return 0
        vault.check_unused(files, leads)
        vsyms = sorted({x.split("|")[1] for x in leads})
        bars = [b for b in history.load(files, vsyms, vault.DESIGN_LAST_YEAR, None)
                if b.ts.date().isoformat() >= f"{vault.DESIGN_LAST_YEAR}-10-01"]
        print(f"{len(bars)} bars loaded (look-back from Oct {vault.DESIGN_LAST_YEAR}, trades only from {vault.VAULT_START})")
        design = {}
        if a.design:
            design = {r["lead"].removesuffix("|wide"): r for r in _json.loads(files.read(a.design) or "[]")}
        stamp = date.today().isoformat()
        res = fe.run(bars, files, leads, design=design)
        md = fe.report(res, stamp)
        base = f"knowledge-base/research/patterns/vault-{a.name + '-' if a.name else ''}{stamp}"
        files.write(base + ".md", md, "Vault run")
        files.write(base + ".json", _json.dumps(res, indent=1), "Vault run")
        print(md)
        return 0
    syms = a.symbols.split(",") if a.symbols else sorted({s for g in GROUPS.values() for s in g})
    if a.action in ("scalp", "minute") and not a.symbols:
        syms = ["SPY", "QQQ", "IWM"]
    if a.action == "combined" and not a.symbols:
        syms = _json.loads(files.read(a.config or "config/desk/desk-v1.json"))["symbols"]
    bars = vault.design_only(history.load(files, syms, a.first_year, vault.DESIGN_LAST_YEAR))
    print(f"{len(bars)} design bars loaded")
    if a.action == "cases":
        from .research import case_studies as cs
        res = cs.study(bars)
        stamp = date.today().isoformat()
        files.write(f"knowledge-base/research/patterns/event-footprints-{stamp}.md", cs.report(res, stamp),
                    "Event footprints")
        files.write(f"knowledge-base/research/patterns/event-footprints-{stamp}.json",
                    _json.dumps(res, indent=0, default=str), "Event footprints")
        print(cs.report(res, stamp))
        return 0
    if a.action == "open":
        # Al Brooks's opening claims: measure them first, then scan the rules drawn from them
        from .research import brooks_open as bo
        from .research.days import build_days
        stamp = date.today().isoformat()
        md = bo.report(bo.measure(build_days(bars)), stamp, bo.measure({"RW": bo.random_walk()})["RW"])
        files.write(f"knowledge-base/research/patterns/brooks-open-facts-{stamp}.md", md, "Brooks open facts")
        print(md)
        a.rules, a.name = "O", "brooks-open"
    if a.action == "chop":
        # the choppy-day sit-out filter (chop.py): live setup with and without it, design years only
        from .research import chop_test as ct
        stamp = date.today().isoformat()
        raw = files.read("config/params.json")
        base = _json.loads(raw) if raw else None
        if base is None:
            from . import params as _pm
            base = _pm.default_params()
        res = ct.run(bars, base)
        md = ct.report(res, stamp)
        out = f"knowledge-base/research/patterns/chop-filter-{a.name + '-' if a.name else ''}{stamp}"
        files.write(out + ".md", md, "Choppy-day filter test")
        files.write(out + ".json", _json.dumps(res, indent=1, default=str), "Choppy-day filter test")
        print(md)
        return 0
    if a.action == "trend":
        # the trend-day pullback rule (strategies/trend_day.py) on SPY/QQQ/IWM, design years only
        from .research import trend_test as tt
        stamp = date.today().isoformat()
        raw = files.read("config/params.json")
        base = _json.loads(raw) if raw else None
        if base is None:
            from . import params as _pm
            base = _pm.default_params()
        if (a.name or "").startswith("repeat"):
            # trend-day repeat (0.1% fixed targets, both ways), Dec 18; side table on the other 5 ETFs
            res = tt.run_repeat(bars, base, files, free=a.name.startswith("repeat-free"),
                                half=a.name.startswith("repeat-half") and not a.name.startswith("repeat-halfstop"),
                                halfstop=a.name.startswith("repeat-halfstop"))
            md = tt.report_repeat(res, stamp)
        else:
            res = tt.run(bars, base, files)
            md = tt.report(res, stamp)
        out = f"knowledge-base/research/patterns/trend-day-{a.name + '-' if a.name else ''}{stamp}"
        files.write(out + ".md", md, "Trend-day rule test")
        files.write(out + ".json", _json.dumps(res, indent=1, default=str), "Trend-day rule test")
        print(md)
        return 0
    if a.action == "combined":
        # the combined desk (research/combined_desk.py): several strategies at once, a kind-of-day selector,
        # judged as one portfolio; mix, selector and pass rules pre-registered in the desk file's page
        from .research import combined_desk as cd
        stamp = date.today().isoformat()
        raw = files.read("config/params.json")
        base = _json.loads(raw) if raw else None
        if base is None:
            from . import params as _pm
            base = _pm.default_params()
        cfg = cd.load_config(files.read(a.config or cd.CONFIG))
        res = cd.run(bars, base, cfg, files, workers=a.workers)
        md = cd.report(res, stamp)
        out = f"knowledge-base/research/patterns/combined-{cfg['name']}-{a.name + '-' if a.name else ''}{stamp}"
        files.write(out + ".md", md, "Combined desk test")
        files.write(out + ".json", _json.dumps(res, indent=1, default=str), "Combined desk test")
        files.append(cd.tt.TRIALS_FILE, cd.trial_lines(res, stamp), "Combined desk trials")
        print(md)
        return 0
    if a.action == "noise":
        # senior expert's candidate 2, the noise-band breakout (strategies/noise_band.py), design years only
        from .research import noise_band_test as nt
        stamp = date.today().isoformat()
        raw = files.read("config/params.json")
        base = _json.loads(raw) if raw else None
        if base is None:
            from . import params as _pm
            base = _pm.default_params()
        res = nt.run(bars, base, files)
        md = nt.report(res, stamp)
        out = f"knowledge-base/research/patterns/noise-band-{a.name + '-' if a.name else ''}{stamp}"
        files.write(out + ".md", md, "Noise-band breakout test")
        files.write(out + ".json", _json.dumps(res, indent=1, default=str), "Noise-band breakout test")
        files.append(nt.tt.TRIALS_FILE, nt.trial_lines(res, stamp), "Noise-band breakout trials")
        print(md)
        return 0
    if a.action == "early":
        # senior expert's candidate 1, the early-extreme reversal (strategies/early_extreme.py), design years only
        from .research import early_extreme_test as et
        stamp = date.today().isoformat()
        raw = files.read("config/params.json")
        base = _json.loads(raw) if raw else None
        if base is None:
            from . import params as _pm
            base = _pm.default_params()
        res = et.run(bars, base, files)
        md = et.report(res, stamp)
        out = f"knowledge-base/research/patterns/early-extreme-{a.name + '-' if a.name else ''}{stamp}"
        files.write(out + ".md", md, "Early-extreme reversal test")
        files.write(out + ".json", _json.dumps(res, indent=1, default=str), "Early-extreme reversal test")
        files.append(et.tt.TRIALS_FILE, et.trial_lines(res, stamp), "Early-extreme reversal trials")
        print(md)
        return 0
    if a.action == "late":
        # senior expert's candidate 5, the late-day range breakout (strategies/late_range.py), design years only
        from .research import late_range_test as lt
        stamp = date.today().isoformat()
        raw = files.read("config/params.json")
        base = _json.loads(raw) if raw else None
        if base is None:
            from . import params as _pm
            base = _pm.default_params()
        res = lt.run(bars, base, files)
        md = lt.report(res, stamp)
        out = f"knowledge-base/research/patterns/late-range-{a.name + '-' if a.name else ''}{stamp}"
        files.write(out + ".md", md, "Late-day range breakout test")
        files.write(out + ".json", _json.dumps(res, indent=1, default=str), "Late-day range breakout test")
        files.append(lt.tt.TRIALS_FILE, lt.trial_lines(res, stamp), "Late-day range breakout trials")
        print(md)
        return 0
    if a.action == "gap":
        # senior expert's candidate 3, the gap-day EMA continuation (strategies/gap_ema.py), design years only
        from .research import gap_ema_test as gt
        stamp = date.today().isoformat()
        raw = files.read("config/params.json")
        base = _json.loads(raw) if raw else None
        if base is None:
            from . import params as _pm
            base = _pm.default_params()
        res = gt.run(bars, base, files)
        md = gt.report(res, stamp)
        out = f"knowledge-base/research/patterns/gap-ema-{a.name + '-' if a.name else ''}{stamp}"
        files.write(out + ".md", md, "Gap-day EMA continuation test")
        files.write(out + ".json", _json.dumps(res, indent=1, default=str), "Gap-day EMA continuation test")
        files.append(gt.tt.TRIALS_FILE, gt.trial_lines(res, stamp), "Gap-day EMA continuation trials")
        print(md)
        return 0
    if a.action == "h2":
        # senior expert's candidate 4, the H2/L2 pullback with the daily trend (strategies/h2_trend.py), design years only
        from .research import h2_trend_test as ht
        stamp = date.today().isoformat()
        raw = files.read("config/params.json")
        base = _json.loads(raw) if raw else None
        if base is None:
            from . import params as _pm
            base = _pm.default_params()
        res = ht.run(bars, base, files)
        md = ht.report(res, stamp)
        out = f"knowledge-base/research/patterns/h2-trend-{a.name + '-' if a.name else ''}{stamp}"
        files.write(out + ".md", md, "H2/L2 trend pullback test")
        files.write(out + ".json", _json.dumps(res, indent=1, default=str), "H2/L2 trend pullback test")
        files.append(ht.tt.TRIALS_FILE, ht.trial_lines(res, stamp), "H2/L2 trend pullback trials")
        print(md)
        return 0
    if a.action == "cand":
        # one pre-registered candidate from the senior expert's list: --rules <module>, which names
        # research/<module>_test.py (run, report, trial_lines, FILE_PREFIX, tt); design years only
        import importlib
        mod = a.rules.strip()
        if not mod.replace("_", "").isalnum():
            raise SystemExit(f"bad candidate module name {mod!r}")
        ct = importlib.import_module(f".research.{mod}_test", __package__)
        stamp = date.today().isoformat()
        raw = files.read("config/params.json")
        base = _json.loads(raw) if raw else None
        if base is None:
            from . import params as _pm
            base = _pm.default_params()
        # the Dec 21 candidates were pre-registered while the one-index-bet limit was live (removed from
        # live trading Dec 22): keep it on here so every candidate runs exactly as written down
        from .research.trend_test import index_bet_limit_on
        with index_bet_limit_on():
            res = ct.run(bars, base, files)
        md = ct.report(res, stamp)
        out = f"knowledge-base/research/patterns/{ct.FILE_PREFIX}-{a.name + '-' if a.name else ''}{stamp}"
        files.write(out + ".md", md, f"{ct.FILE_PREFIX} test")
        files.write(out + ".json", _json.dumps(res, indent=1, default=str), f"{ct.FILE_PREFIX} test")
        trials_file = getattr(ct, "TRIALS_FILE", None) or ct.tt.TRIALS_FILE
        files.append(trials_file, ct.trial_lines(res, stamp), f"{ct.FILE_PREFIX} trials")
        if hasattr(ct, "records"):   # the common record of every test (knowledge-base/rules/test-records.md)
            from pathlib import Path as _P
            from .research import records as _rec
            years = sorted({b.ts.date().isoformat()[:4] for b in bars})
            for path, blob in _rec.build(ct.records(res), ct.FILE_PREFIX, stamp, years).items():
                fp = _P(a.root) / path
                fp.parent.mkdir(parents=True, exist_ok=True)
                fp.write_bytes(blob)
        print(md)
        return 0
    if a.action == "ladder":
        # the full checks for stage-1 leads (--rules "B9as_60|QQQ,O2f_5|UNG")
        from .research import ladder as rl
        stamp = date.today().isoformat()
        res = rl.check(bars, files, [x for x in a.rules.split(",") if x])
        md = rl.report(res, stamp)
        base = f"knowledge-base/research/patterns/leads-{a.name + '-' if a.name else ''}{stamp}"
        files.write(base + ".md", md, "Lead checks")
        files.write(base + ".json", _json.dumps(res, indent=1), "Lead checks")
        print(md)
        return 0
    if a.action == "minute":
        # 1-minute re-check of short-hold leads (--rules "Q60f_5|SPY,Q60f_5|QQQ")
        from .research import minute_check as mc
        from .research import scalp as sc
        from .research.days import build_days
        stamp = date.today().isoformat()
        by = {s: v for s, v in build_days(bars).items() if s in syms}
        m1 = vault.design_only(history.load(files, syms, a.first_year, vault.DESIGN_LAST_YEAR, tf="1min"))
        sc.attach_minutes(by, m1)
        del m1
        print(f"1-minute bars cover {100 * sc.minute_coverage(by):.0f}% of design days")
        md = mc.report(mc.compare(by, [x for x in a.rules.split(",") if x]), stamp)
        files.write(f"knowledge-base/research/patterns/minute-check-{a.name + '-' if a.name else ''}{stamp}.md",
                    md, "1-minute re-check")
        print(md)
        return 0
    if a.action == "scalp":
        # Nil's 0.1% scalps: what win rate is needed vs achieved, then the counted tests
        from .research import scalp as sc
        from .research.days import build_days
        stamp = date.today().isoformat()
        by = {s: v for s, v in build_days(bars).items() if s in syms}
        # 1-minute bars (when downloaded) settle which of stop and target came first inside a 5-minute bar
        m1 = vault.design_only(history.load(files, syms, a.first_year, vault.DESIGN_LAST_YEAR, tf="1min"))
        sc.attach_minutes(by, m1)
        del m1
        cov = sc.minute_coverage(by)
        print(f"1-minute bars cover {100 * cov:.0f}% of design days")
        md = sc.report(sc.measure(by), stamp, cov)
        files.write(f"knowledge-base/research/patterns/scalp-facts-{stamp}.md", md, "Scalp facts")
        print(md)
        a.rules, a.name = "S", "scalp"
    res = rs.scan(bars, files, syms, only=a.rules or None, days=by if a.action == "scalp" else None,
                  ordinary=a.ordinary)
    if a.ordinary:
        a.name = (a.name + "-" if a.name else "") + "ordinary"
    stamp = res["run"][:10]
    base = f"knowledge-base/research/patterns/scan-{a.name + '-' if a.name else ''}{stamp}"
    files.write(base + ".md", rs.report(res), "Pattern scan")
    files.write(base + ".json", _json.dumps(res, indent=0, default=str), "Pattern scan")
    rs.log_trials(files, res)
    print(f"{sum(1 for r in res['results'] if r['candidate'])} candidates of {res['tests_this_run']} tests")
    return 0


def cmd_lab(a) -> int:
    """Past-data test of strategies (GitHub Actions strategy-lab). Never trades or writes settings."""
    from . import lab
    from .storage import LocalFileStore
    if a.combine:
        print(lab.combine(a.combine, a.out_dir, a.stamp or date.today().isoformat(),
                          a.name or ("strategies-exits" if a.exits else "strategies")))
        return 0
    names = a.strategies.split(",") if a.strategies else list(lab.COURSE_STRATEGIES)
    files = LocalFileStore(a.root)
    last = a.last_year or date.today().year
    lab.main_run(files, a.out, a.group, names, a.first_year, last, a.random_runs, a.prior_trials,
                 exits_test=a.exits, exit_set=a.exit_set)
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="trading-agent")
    sub = ap.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("backtest", help="replay history through the engine")
    b.add_argument("--params", default=str(REPO / "config/params.json"))
    b.add_argument("--data", default=str(REPO / "data/bars/1min"))
    b.add_argument("--resample", type=int, default=5)
    b.add_argument("--start"); b.add_argument("--end")
    b.add_argument("--synthetic", action="store_true")
    b.add_argument("--days", type=int, default=60)
    b.add_argument("--seed", type=int, default=7)
    b.add_argument("--json", action="store_true")
    b.add_argument("--group", help="trade only one instrument group (equity_index, sectors, commodities)")
    b.add_argument("--symbols", help="comma-separated symbols to trade")
    b.set_defaults(fn=cmd_backtest)

    p = sub.add_parser("params", help="show, list or validate parameters")
    p.add_argument("action", choices=["show", "paths", "validate", "init"])
    p.add_argument("--params", default=str(REPO / "config/params.json"))
    p.add_argument("--force", action="store_true", help="init: overwrite an existing file")
    p.set_defaults(fn=cmd_params)

    def where(x):
        x.add_argument("--repo", default=str(REPO))
        x.add_argument("--s3", action="store_true", help="use the AWS bucket instead of a local checkout")
        x.add_argument("--bucket", help="bucket name (default: STATE_BUCKET env var)")

    r = sub.add_parser("review", help="nightly review steps")
    r.add_argument("action", choices=["prepare", "agents", "prompt", "check", "validate"],
                   help="prepare: facts + packet; agents: run the 3 agents via the Claude API; "
                        "prompt: print one agent's full input (in-channel version); "
                        "check: check one in-channel agent file; validate: plain-code validator")
    r.add_argument("--day", default=date.today().isoformat())
    r.add_argument("--role", choices=["learner", "analyst", "strategist", "critic"])
    r.add_argument("--who", default="in-channel subagent")
    where(r)
    r.set_defaults(fn=cmd_review)

    sp = sub.add_parser("sign-params", help="HUMAN ONLY: sign settings so the live runner trades them")
    sp.add_argument("--who", required=True)
    sp.add_argument("--params", help="file to sign (default: the current settings file in the store)")
    sp.add_argument("--approve", help="also approve a strategy, e.g. groups.sectors.strategies.<name>")
    sp.add_argument("--enable", action="append", metavar="groups.G.strategies.S",
                    help="turn a strategy on and approve it in your name (repeatable); "
                         "symbols.SYM.strategies.S does it for one ETF only")
    sp.add_argument("--disable", action="append", metavar="groups.G.strategies.S",
                    help="turn a strategy off (repeatable); symbols.SYM.strategies.S for one ETF only")
    sp.add_argument("--set", action="append", metavar="PATH=VALUE",
                    help="set one value in your name (repeatable), e.g. symbols.QQQ.strategies.qqq_pair.params.risk_share=1.0")
    sp.add_argument("--dry-run", action="store_true", help="print what would change and sign nothing")
    sp.add_argument("--ssm-param", default="/trading-app/params-signing-key")
    sp.add_argument("--region", default="us-east-2")
    where(sp)
    sp.set_defaults(fn=cmd_sign_params)

    sr = sub.add_parser("sign-rulebook", help="HUMAN ONLY: sign a rule table (rows can only restrict)")
    sr.add_argument("--who", required=True)
    sr.add_argument("--rulebook", help="file to sign (default: the current rule table in the store)")
    sr.add_argument("--ssm-param", default="/trading-app/params-signing-key")
    sr.add_argument("--region", default="us-east-2")
    where(sr)
    sr.set_defaults(fn=cmd_sign_rulebook)

    rp = sub.add_parser("report", help="build the daily report")
    rp.add_argument("--day", default=date.today().isoformat())
    where(rp)
    rp.set_defaults(fn=cmd_report)

    h = sub.add_parser("reset-halt", help="HUMAN ONLY: clear the 10%% drawdown halt")
    h.add_argument("--confirm", default="")
    h.add_argument("--who", required=True)
    h.add_argument("--equity", type=float, required=True)
    h.add_argument("--state", default=str(REPO / ".state/runner.pkl"))
    h.add_argument("--s3", action="store_true")
    h.add_argument("--bucket")
    h.add_argument("--repo", default=str(REPO))
    h.set_defaults(fn=cmd_reset_halt)

    for name, text in (("pause", "HUMAN ONLY: stop new trades (exits and stops still run); logged as an override"),
                       ("resume", "HUMAN ONLY: allow new trades again; logged as an override")):
        x = sub.add_parser(name, help=text)
        x.add_argument("--who", required=True)
        x.add_argument("--reason", help="why, in a few words (shows in the evening report)")
        where(x)
        x.set_defaults(fn=cmd_pause)

    o = sub.add_parser("override", help="HUMAN ONLY: log something done by hand, e.g. a trade closed in Alpaca")
    o.add_argument("kind", choices=["manual-trade", "manual-close", "note"])
    o.add_argument("--who", required=True)
    o.add_argument("--note", help="what and why")
    o.add_argument("--symbol")
    where(o)
    o.set_defaults(fn=cmd_override)

    dc = sub.add_parser("discipline", help="run the discipline audit for a day")
    dc.add_argument("--day", default=date.today().isoformat())
    where(dc)
    dc.set_defaults(fn=cmd_discipline)

    lb = sub.add_parser("lab", help="past-data test of strategies on one group (never trades)")
    lb.add_argument("--group", choices=["equity_index", "sectors", "commodities"])
    lb.add_argument("--strategies", help="comma-separated; default: all course strategies")
    lb.add_argument("--root", default=str(REPO), help="folder holding config/ and history/5min/")
    lb.add_argument("--first-year", type=int, default=2016)
    lb.add_argument("--last-year", type=int)
    lb.add_argument("--random-runs", type=int, default=200)
    lb.add_argument("--prior-trials", type=int, default=0)
    lb.add_argument("--out", default="lab-results/group.json")
    lb.add_argument("--combine", nargs="+", help="merge per-group JSON files into the results page")
    lb.add_argument("--out-dir", default=str(REPO / "knowledge-base/test-results"))
    lb.add_argument("--stamp")
    lb.add_argument("--exits", action="store_true", help="also try each exit rule set (lab.EXIT_SETS)")
    lb.add_argument("--exit-set", help="run with this one exit rule set from lab.EXIT_SETS")
    lb.add_argument("--name", help="results file name for --combine")
    lb.set_defaults(fn=cmd_lab)

    rs_ = sub.add_parser("research", help="our own pattern research on the design years (never trades)")
    rs_.add_argument("action", choices=["events", "scan", "cases", "open", "scalp", "minute", "ladder", "vault", "chop", "trend", "early", "noise", "late", "gap", "h2", "combined", "cand"])
    rs_.add_argument("--design", help="vault: the ladder results json the leads passed on, to compare against")
    rs_.add_argument("--rules", default="", help="scan only ids starting with these prefixes, e.g. B")
    rs_.add_argument("--name", default="", help="results file name part, e.g. brooks")
    rs_.add_argument("--root", default=str(REPO))
    rs_.add_argument("--only", help="events: comma-separated sources (bls-releases, earnings-8k, insider-purchases, fomc-check)")
    rs_.add_argument("--symbols", help="scan: comma-separated ETFs (default all eight)")
    rs_.add_argument("--first-year", type=int, default=2016)
    rs_.add_argument("--config", help="combined: the desk file (default config/desk/desk-v1.json)")
    rs_.add_argument("--workers", type=int, help="combined: parallel runs (default: one per CPU)")
    rs_.add_argument("--ordinary", action="store_true",
                     help="scan: judge rules on ordinary sessions only (big-news sessions reported apart)")
    rs_.set_defaults(fn=cmd_research)

    sm = sub.add_parser("sme", help="knowledge analyst + senior trading expert (never trades)")
    sm.add_argument("action", choices=["status", "analyst", "senior", "all", "dataset"])
    sm.add_argument("--s3", action="store_true", help="use the AWS bucket instead of this checkout")
    sm.add_argument("--bucket")
    sm.add_argument("--repo", default=str(REPO))
    sm.add_argument("--budget", type=float, default=780.0, help="analyst: seconds before stopping (resumes later)")
    sm.add_argument("--force", action="store_true", help="senior: rank even if sources are pending or unchanged")
    sm.set_defaults(fn=cmd_sme)

    a = ap.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    sys.exit(main())
