# 01-infra

CDK app for the backend: Cognito, AppSync Events, the dispatcher Lambda, and one AgentCore Runtime per demo (`agents/NN-name/`).

## How do I synthesize and test the backend?

Prerequisites: Python 3.13, [uv](https://docs.astral.sh/uv/), Node.js 20+.

```bash
# From the repository root: cdk.json runs ../.venv/bin/python app.py
uv venv .venv --python 3.13 && source .venv/bin/activate
uv pip install -r 01-infra/requirements.txt -r 01-infra/requirements-dev.txt

cd 01-infra
npx cdk synth        # builds each agent's deployment_package.zip (arm64, no Docker)
python -m pytest tests -q
```

To deploy, use `./deploy.sh` from the repository root (see the [root README](../README.md)).
