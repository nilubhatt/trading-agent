"""Which files AWS owns and which the GitHub repo owns, for the S3 <-> GitHub sync.

AWS (the Lambdas) writes the day's data, journals, review outcomes, audit trail, reports and
the signed settings. The repo (Nil, and the review agents in the channel version) owns the rest
of the knowledge base. Each of those files has one owner, so the sync never overwrites in both
directions. The agents' daily answers are write-once and travel both ways. Used by ``.github/workflows/sync.yml`` through
``python -m trading_agent.sync_paths``.
"""

from __future__ import annotations

import sys

AWS_OWNED = [
    "data/",
    "signals/",
    "knowledge-base/journal/",
    "knowledge-base/premarket/",
    "knowledge-base/experiments/",
    "knowledge-base/test-results/",
    "knowledge-base/changelog.md",
    "knowledge-base/lessons.md",
    "review/outcomes/",
    "review/discipline/",
    "review/reconcile/",
    "knowledge-base/reconciliation/",
    "knowledge-base/sme/",
    "knowledge-base/dataset/",
    "control/",
    "review/inbox/*/facts.json",
    "review/inbox/*/packet.md",
    "review/inbox/*/learning-packet.md",
    "audit/",
    "reports/",
    # the bar-by-bar decision log (features, rule, signals, actions per ETF per bar); Nil "Yes, add the log" Dec 23
    "decisions/",
    "config/params.json",
    "config/params.sig",
    "config/rulebook.json",
    "config/rulebook.sig",
]

REPO_OWNED = [
    "knowledge-base/",  # minus the AWS-owned files above
    # One-time setup for phone deploys: in S3 so CloudFormation's quick-create link can read it
    # (INSTALL.md, "Deploy from your phone"). Only the sync role and Nil can write it.
    "infra/deploy-access.yaml",
    # One-time setup for the phone sign button (INSTALL.md, "Sign settings from your phone").
    "infra/sign-access.yaml",
    # The code, so Nil can run the human-only commands (sign-params) from AWS CloudShell
    # without GitHub access. Nothing in AWS runs it from here; Lambdas use the deployed package.
    "src/",
]

# The review agents' answers are written once per day: in the repo by the channel version, or in
# S3 by the API version. They travel both ways so each side always has them.
AGENT_ANSWERS = [
    "review/inbox/*/learning.json",
    "review/inbox/*/analysis.json",
    "review/inbox/*/proposals.json",
    "review/inbox/*/critiques.json",
    "audit/*/learner.json",
    "audit/*/analyst.json",
    "audit/*/strategist.json",
    "audit/*/critic.json",
]


def s3_to_repo_args() -> list[str]:
    """Include filters for `aws s3 sync s3://.../repo/ .` (AWS-owned files only)."""
    args = ["--exclude", "*"]
    for p in AWS_OWNED + AGENT_ANSWERS:
        args += ["--include", p + "*" if p.endswith("/") else p]
    return args


def repo_to_s3_args() -> list[str]:
    """Filters for `aws s3 sync . s3://.../repo/` (repo-owned files only)."""
    args = ["--exclude", "*"]
    for p in REPO_OWNED:
        args += ["--include", p + "*" if p.endswith("/") else p]
    for p in AWS_OWNED:
        args += ["--exclude", p + "*" if p.endswith("/") else p]
    for p in AGENT_ANSWERS:  # last filter wins
        args += ["--include", p]
    args += ["--exclude", "*__pycache__*"]
    return args


def restore_mtimes(root: str = ".") -> int:
    """Set each tracked file's modified time to its last commit time.

    A fresh checkout stamps every file "now", which would make `aws s3 sync` re-upload the whole
    repo every run (and re-fire the validator's S3 trigger). With commit times, only files that
    changed since they were last uploaded go up.
    """
    import os
    import subprocess

    out = subprocess.run(["git", "log", "--format=@%ct", "--name-only", "--no-renames"],
                         cwd=root, capture_output=True, text=True, check=True).stdout
    seen: set[str] = set()
    stamp = 0
    for line in out.splitlines():
        if line.startswith("@"):
            stamp = int(line[1:])
        elif line and line not in seen:
            seen.add(line)
            path = os.path.join(root, line)
            if os.path.isfile(path):
                os.utime(path, (stamp, stamp))
    return len(seen)


if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else ""
    if which == "restore-mtimes":
        print(f"restored times on {restore_mtimes()} files")
        sys.exit(0)
    args = s3_to_repo_args() if which == "s3-to-repo" else repo_to_s3_args() if which == "repo-to-s3" else None
    if args is None:
        sys.exit("usage: python -m trading_agent.sync_paths s3-to-repo|repo-to-s3|restore-mtimes")
    print(" ".join(f"'{a}'" for a in args))
