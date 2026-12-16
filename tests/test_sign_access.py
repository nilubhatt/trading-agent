"""The phone signing button must stay a human-only step.

- The workflow only runs by hand, only on main, and only inside the "sign-settings" GitHub
  environment, which Nil set to need his approval.
- Its AWS role trusts only a job in that environment, and can touch only the signing key and the
  signed settings files.
- The deploy roles still can't read the signing key."""
import pathlib

import pytest

yaml = pytest.importorskip("yaml")  # not installed on the GitHub runner; checked locally

ROOT = pathlib.Path(__file__).resolve().parents[1]


class _CfnLoader(yaml.SafeLoader):
    pass


def _tag(loader, suffix, node):
    if isinstance(node, yaml.ScalarNode):
        return loader.construct_scalar(node)
    if isinstance(node, yaml.SequenceNode):
        return loader.construct_sequence(node)
    return loader.construct_mapping(node)


_CfnLoader.add_multi_constructor("!", _tag)


def _workflow():
    return yaml.safe_load((ROOT / ".github/workflows/sign-params.yml").read_text())


def _sign_role():
    doc = yaml.load((ROOT / "infra/sign-access.yaml").read_text(), Loader=_CfnLoader)
    return doc["Resources"]["GitHubSignRole"]["Properties"]


def test_workflow_runs_only_by_hand_on_main_in_the_approval_environment():
    wf = _workflow()
    triggers = wf.get(True) or wf.get("on")  # PyYAML reads "on" as True
    assert list(triggers) == ["workflow_dispatch"]
    job = wf["jobs"]["sign"]
    assert job["environment"] == "sign-settings"
    assert "refs/heads/main" in job["if"]
    assert "--who nil" in (ROOT / ".github/workflows/sign-params.yml").read_text()


def test_sign_role_trusts_only_the_environment():
    stmt = _sign_role()["AssumeRolePolicyDocument"]["Statement"]
    assert len(stmt) == 1
    subs = stmt[0]["Condition"]["StringEquals"]["token.actions.githubusercontent.com:sub"]
    assert subs and all(":environment:${Environment}" in s for s in subs)
    assert not any("ref:refs/heads" in s for s in subs)


def test_sign_role_touches_only_the_key_and_the_settings():
    stmts = _sign_role()["Policies"][0]["PolicyDocument"]["Statement"]
    actions = {}
    for s in stmts:
        assert s["Effect"] == "Allow"
        for a in ([s["Action"]] if isinstance(s["Action"], str) else s["Action"]):
            actions.setdefault(a, []).append(s)
    assert set(actions) == {"ssm:GetParameter", "kms:Decrypt", "s3:GetObject", "s3:PutObject", "s3:ListBucket"}
    (ssm,) = actions["ssm:GetParameter"]
    assert ssm["Resource"].endswith("parameter${SigningKeyName}")
    (kms,) = actions["kms:Decrypt"]
    assert kms["Condition"]["StringEquals"]["kms:ViaService"].startswith("ssm.")
    (put,) = actions["s3:PutObject"]
    assert sorted(r.split("/repo/")[1] for r in put["Resource"]) == [
        "config/params.json", "config/params.sig", "data/overrides/*"]


def test_deploy_roles_still_have_no_ssm():
    text = (ROOT / "infra/deploy-access.yaml").read_text()
    doc = yaml.load(text, Loader=_CfnLoader)
    for name, res in doc["Resources"].items():
        if res["Type"] != "AWS::IAM::Role":
            continue
        for pol in res["Properties"].get("Policies", []):
            for s in pol["PolicyDocument"]["Statement"]:
                acts = [s["Action"]] if isinstance(s["Action"], str) else s["Action"]
                if s["Effect"] == "Allow":
                    assert not any(a.startswith("ssm:") for a in acts), (name, s.get("Sid"))
