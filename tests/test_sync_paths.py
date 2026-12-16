import fnmatch

from trading_agent import sync_paths


def _would_sync(args, path):
    """aws s3 sync filter semantics: later filters win; everything starts included."""
    keep = True
    for flag, pat in zip(args[::2], args[1::2]):
        if fnmatch.fnmatch(path, pat):
            keep = flag == "--include"
    return keep


def test_repo_never_overwrites_what_aws_owns():
    up = sync_paths.repo_to_s3_args()
    for path in ["config/params.json", "config/params.sig", "data/trades/2026-12-14.json",
                 "knowledge-base/changelog.md", "knowledge-base/journal/2026-12-14.md",
                 "review/outcomes/2026-12-14.json", "audit/2026-12-14/validator.json",
                 "src/trading_agent/__pycache__/cli.cpython-312.pyc", ".git/config"]:
        assert not _would_sync(up, path), path
    # the code goes up (Nil runs sign-params from CloudShell, Dec 16) but never comes back down
    for path in ["knowledge-base/strategies/x/README.md", "review/inbox/2026-12-14/critiques.json",
                 "audit/2026-12-14/critic.json", "src/trading_agent/guardrails.py"]:
        assert _would_sync(up, path), path


def test_aws_brings_back_only_its_files():
    down = sync_paths.s3_to_repo_args()
    for path in ["config/params.sig", "reports/2026-12-14.md", "review/inbox/2026-12-14/packet.md",
                 "review/inbox/2026-12-14/proposals.json"]:
        assert _would_sync(down, path), path
    for path in ["knowledge-base/strategies/x/README.md", "src/trading_agent/engine.py", "CLAUDE.md"]:
        assert not _would_sync(down, path), path
