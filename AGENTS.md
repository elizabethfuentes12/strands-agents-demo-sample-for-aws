# AGENTS.md

11 Strands Agents demos on Amazon Bedrock AgentCore Runtime (`01-infra`, CDK, Python 3.13, arm64) plus a React 18 / Vite kiosk UI on CloudFront (`02-frontend`).

## Commands

```bash
# Deploy everything (needs Python 3.13, uv, Node 20+, AWS CLI v2, CDK v2)
KIOSK_PASSWORD='...' AWS_PROFILE=<profile> ./deploy.sh

# Synth backend; needs <repo>/.venv (cdk.json runs ../.venv/bin/python). deploy.sh creates it.
cd 01-infra && npx cdk synth -q

# Agent tests (no model, no AWS); run inside each agent folder, needs strands-agents + pytest
cd 01-infra/agents/01-agent-loop && python test_tools.py     # or: pytest test_tools.py
# Same pattern: 10-memory-poisoning/test_gate.py, 11-chaos-resilience/test_hooks.py
# common/test_guardrails.py has no runner: use `cd 01-infra/agents/common && pytest test_guardrails.py`

# Frontend build
cd 02-frontend/web && npm ci && npm run build
```

## Gotchas

- `cdk synth` builds each agent's `deployment_package.zip` (`01-infra/scripts/create_deployment_package.sh`: arm64 wheels, Python 3.13, no Docker). The construct reuses an existing zip, so `deploy.sh` deletes old zips to force a rebuild. Zips are git-ignored.
- Runtime is `PYTHON_3_13` in `constructs_local/agentcore_runtime.py`. Keep it in sync with `create_deployment_package.sh` (`--python-version 3.13`), `deploy.sh` and the README.
- Agent dependencies in each `agents/NN-name/requirements.txt` are pinned to exact versions on purpose.
- Demo 01 has its own AST-based `calculator` and `current_time` in `tools.py`; it does not use `strands-agents-tools`.
- `01-infra/tests/unit/test_01_infra_stack.py` is the unmodified CDK template and fails to collect (SyntaxError). Do not rely on `pytest 01-infra/tests`.
- `npm run build` rewrites the tracked `02-frontend/web/tsconfig.tsbuildinfo`; do not commit that diff.

## Map

- `01-infra/agents/NN-name/`: one folder per demo; `agents/common/` is shared code copied into every package.
- `01-infra/backend/`: base stack and per-demo stacks. `01-infra/lambdas/`: dispatcher Lambda.
- `02-frontend/`: CDK hosting app; the Vite app is in `02-frontend/web/`.

## Boundaries

- Always: run the tests of any agent you change; run `cdk synth` after infra changes.
- Ask first: adding or bumping a pinned dependency, changing the AgentCore runtime version, deploying to AWS.
- Never: commit account IDs, ARNs, real profile names or secrets; commit `deployment_package.zip`.
