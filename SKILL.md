---
name: bigquery-mcp-adk
description: Connect Google ADK agents to Google's managed BigQuery MCP server over Streamable HTTP, verify authentication and permissions, and run safe schema discovery and SQL analysis. Use when the user wants to configure BigQuery MCP in ADK, authenticate to https://bigquery.googleapis.com/mcp, troubleshoot MCP connection or 401/403 errors, or query and analyze BigQuery datasets via MCP tools.
---

# BigQuery MCP Server with ADK

Connect a Google Agent Development Kit (ADK) agent to Google's managed BigQuery MCP server (`https://bigquery.googleapis.com/mcp`) over Streamable HTTP, verify authentication and connection health, and execute safe schema discovery and SQL analysis.

## Directory Structure

When downloaded and placed in your Cursor project (e.g., `.cursor/skills/bigquery-mcp-adk/`), this skill is organized into runnable source code, templates, and reference guides:

- `src/bigquery_agent/__init__.py` — ADK package entrypoint exposing `agent.py` for `adk web` and `adk run`.
- `src/bigquery_agent/agent.py` — Complete runnable ADK `LlmAgent` and `McpToolset` implementation with dynamic ADC token refresh.
- `src/verify_connection.py` — Standalone preflight script to verify ADC credentials, headers, and MCP endpoint reachability before starting the agent.
- `assets/env.example.txt` — Environment variable template (`GOOGLE_CLOUD_PROJECT`, `GOOGLE_GENAI_USE_VERTEXAI`, `GOOGLE_CLOUD_LOCATION`, `GEMINI_MODEL`).
- `assets/requirements.txt` — Python dependencies (`google-adk[mcp]`, `google-auth`, `python-dotenv`, `httpx`).
- `reference/iam-and-setup.md` — GCP API enablement commands, required IAM roles (`roles/mcp.toolUser`, `roles/bigquery.jobUser`, `roles/bigquery.dataViewer`), and troubleshooting for `401`/`403`/`404` errors.
- `reference/sql-safety-guidelines.md` — Safe read-only schema discovery and cost-aware GoogleSQL query rules.

## Quickstart in Cursor

1. **Install dependencies:**
   ```bash
   pip install -r assets/requirements.txt
   ```
2. **Configure environment variables:**
   Copy `assets/env.example.txt` to `.env` in your working directory (`cp assets/env.example.txt .env`) and set `GOOGLE_CLOUD_PROJECT`.
3. **Authenticate locally and enable GCP services:**
   See `reference/iam-and-setup.md` for `gcloud` commands to enable `bigquery.googleapis.com` (and its MCP endpoint) and run `gcloud auth application-default login`.
4. **Verify MCP connectivity:**
   ```bash
   python src/verify_connection.py
   ```
5. **Run the ADK agent:**
   ```bash
   adk web src
   ```
   Or run in CLI mode:
   ```bash
   adk run src/bigquery_agent
   ```

## Workflow

### Step 1: Verify Prerequisites, APIs, and IAM Roles

Ensure the target Google Cloud project has `bigquery.googleapis.com` and `gcloud beta services mcp enable bigquery.googleapis.com` enabled, and that the authenticating principal holds `roles/mcp.toolUser`, `roles/bigquery.jobUser`, and `roles/bigquery.dataViewer`. See `reference/iam-and-setup.md` for exact commands and verification steps.

### Step 2: Establish and Verify the Authenticated Streamable HTTP Connection

Use `src/bigquery_agent/agent.py` as the reference implementation. It configures `McpToolset` with `StreamableHTTPConnectionParams` pointing to `https://bigquery.googleapis.com/mcp`, refreshing ADC bearer tokens and passing `x-goog-user-project`.

Run `python src/verify_connection.py` to validate credentials and test the MCP handshake (`list_dataset_ids`) before running analytical workloads.

### Step 3: Query and Analyze BigQuery Data Safely

Follow the schema-first, read-only rules in `reference/sql-safety-guidelines.md`:
1. Call `list_dataset_ids`, `list_table_ids`, and `get_table_info` before writing SQL.
2. Project explicit columns, filter on partition/cluster columns, qualify tables as `` `project.dataset.table` ``, and apply `LIMIT` clauses.
3. Ground all findings strictly in returned query results and note caveats.

## Key Gotchas

- **Synchronous instantiation for deployment:** Define `LlmAgent` and `McpToolset` synchronously at module scope in `src/bigquery_agent/agent.py`. Cloud Run and Agent Engine deployments fail if instantiated asynchronously.
- **Missing `x-goog-user-project` header:** Google's managed MCP endpoint requires `x-goog-user-project` to attribute quota and BigQuery job billing; omitting it causes `403` rejections.
- **60-minute OAuth token expiration:** Static bearer tokens captured once at import time expire after 60 minutes. Always refresh credentials dynamically when creating headers or sessions.
- **Unfiltered `SELECT *` queries:** Always inspect `get_table_info` first and select only required columns to prevent excessive byte scans.
