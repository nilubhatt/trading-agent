"""The phone deploy's CloudFormation role must cover everything the main stack creates.

If someone adds a new kind of resource to infra/template.yaml, this test fails until
infra/deploy-access.yaml grants it (and Nil updates the one-time access stack)."""
import os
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


def _cfn_role_statements():
    doc = yaml.load((ROOT / "infra/deploy-access.yaml").read_text(), Loader=_CfnLoader)
    role = doc["Resources"]["CloudFormationDeployRole"]["Properties"]
    return role["Policies"][0]["PolicyDocument"]["Statement"]


def test_cfn_role_can_expand_the_sam_transform():
    stmts = {s["Sid"]: s for s in _cfn_role_statements()}
    s = stmts["ExpandTheServerlessTemplate"]
    assert s["Effect"] == "Allow" and s["Action"] == "cloudformation:CreateChangeSet"
    assert s["Resource"].endswith(":aws:transform/Serverless-2016-10-31")


def test_cfn_role_still_cannot_touch_secrets_or_signed_settings():
    stmts = {s["Sid"]: s for s in _cfn_role_statements()}
    assert stmts["SigningStaysHuman"]["Effect"] == "Deny"
    assert stmts["NeverTouchSignedSettings"]["Effect"] == "Deny"
    assert stmts["NotTheseTwoRoles"]["Effect"] == "Deny"


COVERED_TYPES = {
    "AWS::S3::Bucket", "AWS::Lambda::Function", "AWS::Lambda::Permission", "AWS::Lambda::Url",
    "AWS::IAM::Role", "AWS::IAM::OIDCProvider", "AWS::Scheduler::Schedule",
}


def test_every_generated_resource_is_covered():
    tr = pytest.importorskip("samtranslator.translator.transform")
    from samtranslator.yaml_helper import yaml_parse

    os.environ.setdefault("AWS_DEFAULT_REGION", "us-east-2")
    text = (ROOT / "infra/template.yaml").read_text().replace("CodeUri: ../src", "CodeUri: s3://b/k.zip")

    class Loader:
        def load(self):
            return {"AWSLambdaBasicExecutionRole":
                    "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"}

    out = tr.transform(yaml_parse(text), {"ReviewMode": "api"}, Loader())
    for name, res in out["Resources"].items():
        assert res["Type"] in COVERED_TYPES, f"{name} is {res['Type']}: add it to deploy-access.yaml"
        props = res.get("Properties", {})
        if res["Type"] == "AWS::Scheduler::Schedule":
            assert "Function" in props["Name"], f"schedule {props['Name']} is outside schedule/default/*Function*"
        for arn in props.get("ManagedPolicyArns", []):
            assert arn.endswith("/AWSLambdaBasicExecutionRole"), f"{name} attaches {arn}"
