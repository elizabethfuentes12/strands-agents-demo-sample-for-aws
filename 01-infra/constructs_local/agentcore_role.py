"""Minimal execution role for an AgentCore Runtime."""
from aws_cdk import Stack, aws_iam as iam
from constructs import Construct

# Models the browser can select (see agents/common/models.py).
BEDROCK_MODEL_IDS = ["amazon.nova-2-lite-v1:0", "anthropic.claude-sonnet-4-6"]


class AgentCoreRole(Construct):
    def __init__(self, scope: Construct, construct_id: str, *, demo_id: str) -> None:
        super().__init__(scope, construct_id)
        stack = Stack.of(self)

        self.role = iam.Role(
            self,
            "Role",
            role_name=f"strands-demo-{demo_id}-runtime-role",
            assumed_by=iam.ServicePrincipal("bedrock-agentcore.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name(
                    "AWSXRayDaemonWriteAccess"
                ),
            ],
        )
        self.role.add_to_policy(
            iam.PolicyStatement(
                actions=["bedrock:InvokeModel", "bedrock:InvokeModelWithResponseStream"],
                resources=[
                    # us.* profiles route across US regions, so foundation-model ARNs use a region wildcard.
                    *[f"arn:aws:bedrock:*::foundation-model/{m}" for m in BEDROCK_MODEL_IDS],
                    *[f"arn:aws:bedrock:*:{stack.account}:inference-profile/us.{m}" for m in BEDROCK_MODEL_IDS],
                ],
            )
        )
        self.role.add_to_policy(
            iam.PolicyStatement(
                actions=[
                    "aws-marketplace:Subscribe",
                    "aws-marketplace:Unsubscribe",
                    "aws-marketplace:ViewSubscriptions",
                ],
                resources=["*"],
            )
        )
        self.role.add_to_policy(
            iam.PolicyStatement(
                actions=[
                    "logs:CreateLogGroup",
                    "logs:CreateLogStream",
                    "logs:PutLogEvents",
                    "logs:DescribeLogGroups",
                    "logs:DescribeLogStreams",
                ],
                resources=[
                    f"arn:aws:logs:{stack.region}:{stack.account}:log-group:/aws/bedrock-agentcore/*"
                ],
            )
        )
        self.role.add_to_policy(
            iam.PolicyStatement(
                actions=["cloudwatch:PutMetricData"],
                resources=["*"],
                conditions={
                    "StringEquals": {"cloudwatch:namespace": "bedrock-agentcore"}
                },
            )
        )
