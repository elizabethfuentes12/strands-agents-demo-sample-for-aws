# 02-frontend

CDK app that hosts the kiosk SPA (`web/`) on a private S3 bucket behind CloudFront with OAC.

## How do I synthesize and test the web hosting stack?

Prerequisites: Python 3.13, [uv](https://docs.astral.sh/uv/), Node.js 20+, and `web/.env.local` filled from the 01-infra stack outputs (`deploy.sh` writes it).

```bash
# From the repository root: cdk.json runs ../.venv/bin/python app.py
uv venv .venv --python 3.13 && source .venv/bin/activate
uv pip install -r 02-frontend/requirements.txt -r 02-frontend/requirements-dev.txt

cd 02-frontend
npx cdk synth        # runs npm install and npm run build in web/
python -m pytest tests -q
```

To deploy, use `./deploy.sh` from the repository root (see the [root README](../README.md)).
