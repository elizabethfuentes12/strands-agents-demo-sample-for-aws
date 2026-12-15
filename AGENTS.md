# AGENTS.md

## What it does
Sample for AWS events: 11 Strands Agents demos on Amazon Bedrock AgentCore Runtime (01-infra), plus a React kiosk UI hosted on CloudFront (02-frontend). `deploy.sh` deploys everything in one command.

## Structure
- `deploy.sh`: one-click deploy (venv, CDK bootstrap, backend, kiosk user, web build, frontend).
- `01-infra/`: CDK app (`app.py`, `backend/`, `constructs_local/agentcore_runtime.py`, `lambdas/`, `scripts/`). Agents live in `agents/NN-name/` (+ `agents/common/`).
- `02-frontend/`: CDK app for web hosting and the Vite app in `web/`.

## Commands
- Deploy: `KIOSK_PASSWORD='...' AWS_PROFILE=<profile> ./deploy.sh` (needs Python 3.13, uv, Node 20+, AWS CLI v2).
- Synth backend: `cd 01-infra && npx cdk synth` (builds each agent's `deployment_package.zip` with `scripts/create_deployment_package.sh`, arm64 wheels, Python 3.13, no Docker).
- Demo 01 tool tests: `python 01-infra/agents/01-agent-loop/test_tools.py` (needs `strands-agents`).

## Conventions
- Runtimes are `PYTHON_3_13` (constructs_local/agentcore_runtime.py); keep `create_deployment_package.sh`, deploy.sh and README versions in sync.
- Agent dependencies are pinned to exact versions. Demo 01 uses its own `calculator`/`current_time` in `tools.py` (AST-based, no `strands-agents-tools`).
- The CDK construct reuses an existing `deployment_package.zip`; `deploy.sh` deletes old zips so each deploy rebuilds them.
- No account IDs, real profile names or secrets in tracked files.
- `01-infra/tests/unit/test_01_infra_stack.py` is the unmodified CDK template and does not parse (pre-existing).

## State
Python 3.13 migration, pinned deps and own calculator verified by synth and a real deploy of base + demo 01 (stacks destroyed afterwards).
