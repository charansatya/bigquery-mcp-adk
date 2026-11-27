"""Preflight verification script for Google BigQuery MCP authentication and connectivity."""

import asyncio
import json
import sys
from pathlib import Path

# Allow running directly via `python src/verify_connection.py`
SRC_DIR = Path(__file__).resolve().parent
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import httpx
from bigquery_agent.agent import BIGQUERY_MCP_URL, get_bq_mcp_headers


async def verify_bigquery_mcp() -> int:
    print("1. Checking Application Default Credentials (ADC) and project configuration...")
    try:
        headers = get_bq_mcp_headers()
    except Exception as exc:
        print(f"[FAIL] Credential/Project error: {exc}")
        print("       Run: gcloud auth application-default login")
        return 1

    project_id = headers["x-goog-user-project"]
    print(f"[OK]   Resolved billing/quota project: {project_id}")
    print("[OK]   Obtained OAuth2 bearer token.")

    print(f"\n2. Testing MCP initialize handshake against {BIGQUERY_MCP_URL}...")
    init_payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "bigquery-mcp-preflight", "version": "1.0.0"},
        },
    }
    request_headers = {
        **headers,
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }

    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.post(
            BIGQUERY_MCP_URL,
            headers=request_headers,
            content=json.dumps(init_payload),
        )

    if response.status_code == 200:
        print("[OK]   MCP handshake succeeded (HTTP 200).")
        print("       Ready to run: adk web src")
        return 0

    print(f"[FAIL] MCP endpoint returned HTTP {response.status_code}")
    if response.status_code == 401:
        print("       Hint: Token invalid or expired. Re-run `gcloud auth application-default login`.")
    elif response.status_code == 403:
        print(
            "       Hint: Check that MCP service is enabled (`gcloud beta services mcp enable "
            f"bigquery.googleapis.com --project={project_id}`) and your account has "
            "`roles/mcp.toolUser`, `roles/bigquery.jobUser`, and `roles/bigquery.dataViewer`."
        )
    elif response.status_code == 404:
        print(f"       Hint: Verify MCP URL ({BIGQUERY_MCP_URL}) and project settings.")

    print(f"       Response body: {response.text[:500]}")
    return 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(verify_bigquery_mcp()))
