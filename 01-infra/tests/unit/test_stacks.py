import json
from pathlib import Path

import aws_cdk as cdk
from aws_cdk import Stack, assertions

from backend.base_stack import BaseStack
from constructs_local.agentcore_role import AgentCoreRole

INFRA_DIR = Path(__file__).resolve().parents[2]


def test_base_stack_publishes_out_with_iam_and_no_api_key(monkeypatch):
    monkeypatch.chdir(INFRA_DIR)  # Code.from_asset("lambdas/dispatcher") is cwd-relative
    template = assertions.Template.from_stack(BaseStack(cdk.App(), "Base"))
    template.resource_count_is("AWS::AppSync::ApiKey", 0)
    template.has_resource_properties(
        "AWS::AppSync::ChannelNamespace",
        {"Name": "out", "PublishAuthModes": [{"AuthType": "AWS_IAM"}]},
    )
    template.has_resource_properties("AWS::Lambda::Function", {"Architectures": ["arm64"]})


def test_runtime_role_bedrock_resources_are_allowlisted():
    stack = Stack(cdk.App(), "Role")
    AgentCoreRole(stack, "Runtime", demo_id="01")
    policies = assertions.Template.from_stack(stack).find_resources("AWS::IAM::Policy")
    statements = [
        s
        for p in policies.values()
        for s in p["Properties"]["PolicyDocument"]["Statement"]
        if any(a.startswith("bedrock:") for a in s["Action"])
    ]
    resources = json.dumps(statements[0]["Resource"])
    assert '"*"' not in resources
    assert "amazon.nova-2-lite-v1:0" in resources
    assert "anthropic.claude-sonnet-4-6" in resources
