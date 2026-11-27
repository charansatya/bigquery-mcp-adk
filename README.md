# BigQuery MCP ADK Skill

Cursor Agent Skill for connecting a Google [Agent Development Kit (ADK)](https://google.github.io/adk-docs/) agent to Google's managed BigQuery MCP server (`https://bigquery.googleapis.com/mcp`).

## Install in Cursor

1. Copy this folder into your project as `.cursor/skills/bigquery-mcp-adk/` (or `.agents/skills/bigquery-mcp-adk/`).
2. Copy `assets/env.example.txt` to `.env` and set `GOOGLE_CLOUD_PROJECT` to your GCP project ID.
3. Install dependencies and authenticate:

```bash
pip install -r assets/requirements.txt
gcloud auth application-default login
gcloud auth application-default set-quota-project YOUR_PROJECT_ID
```

4. Enable APIs / IAM (see `reference/iam-and-setup.md`), then verify:

```bash
python src/verify_connection.py
adk web src
```

## What's included

| Path | Purpose |
|---|---|
| `SKILL.md` | Skill instructions for Cursor agents |
| `src/bigquery_agent/` | Runnable ADK agent + MCP toolset |
| `src/verify_connection.py` | ADC / MCP preflight check |
| `assets/` | Env template + Python requirements |
| `reference/` | IAM setup + SQL safety guidelines |

## License

Use and adapt freely for your own projects.
