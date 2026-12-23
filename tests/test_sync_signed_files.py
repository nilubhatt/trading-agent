"""The sync always takes a fresh copy of the signed files from AWS (a same-size signature was skipped before,
Dec 22), and never sends the signed files up to AWS."""

from pathlib import Path

from trading_agent import sync_paths

ROOT = Path(__file__).resolve().parents[1]
SIGNED = ("config/params.json", "config/params.sig", "config/rulebook.json", "config/rulebook.sig")


def test_sync_copies_signed_files_down_every_run():
    wf = (ROOT / ".github/workflows/sync.yml").read_text()
    step = wf.split("Signed files, always a fresh copy", 1)[1].split("- name:", 1)[0]
    for f in SIGNED:
        assert f in step
    assert 'aws s3 cp "s3://$BUCKET/repo/$f" "$f"' in step      # bucket -> repo only
    assert "sign-params" not in wf and "sign-rulebook" not in wf


def test_signed_files_stay_aws_owned():
    for f in SIGNED:
        assert f in sync_paths.AWS_OWNED


def test_decision_log_comes_back_from_aws():
    assert "decisions/" in sync_paths.AWS_OWNED
    assert "'decisions/*'" in " ".join(repr(a) for a in sync_paths.s3_to_repo_args())
    wf = (ROOT / ".github/workflows/sync.yml").read_text()
    assert "reports config decisions; do" in wf
