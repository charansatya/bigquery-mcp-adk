"""Runnable Google ADK agent connected to Google's managed BigQuery MCP server."""

import os
from dotenv import load_dotenv
import google.auth
import google.auth.transport.requests
from google.adk.agents import LlmAgent
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams

load_dotenv()

BIGQUERY_MCP_URL = "https://bigquery.googleapis.com/mcp"
DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash")

ALLOWED_BQ_MCP_TOOLS = [
    "list_dataset_ids",
    "get_dataset_info",
    "list_table_ids",
    "get_table_info",
    "execute_sql",
]


def get_bq_mcp_headers() -> dict[str, str]:
    """Resolve fresh ADC bearer credentials and user project header for BigQuery MCP."""
    credentials, default_project = google.auth.default(
        scopes=["https://www.googleapis.com/auth/bigquery"]
    )
    if not credentials.valid or credentials.expired:
        credentials.refresh(google.auth.transport.requests.Request())

    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT") or default_project
    if not project_id:
        raise ValueError(
            "GOOGLE_CLOUD_PROJECT is not set and no default gcloud project was found. "
            "Set GOOGLE_CLOUD_PROJECT in your .env file or run `gcloud config set project <PROJECT_ID>`."
        )

    return {
        "Authorization": f"Bearer {credentials.token}",
        "x-goog-user-project": project_id,
    }


# Define toolset and root_agent synchronously at module scope for ADK CLI / Cloud Run compatibility
bigquery_toolset = McpToolset(
    connection_params=StreamableHTTPConnectionParams(
        url=BIGQUERY_MCP_URL,
        headers=get_bq_mcp_headers(),
    ),
    tool_filter=ALLOWED_BQ_MCP_TOOLS,
)

root_agent = LlmAgent(
    name="bigquery_analyst",
    model=DEFAULT_MODEL,
    description="Connects to BigQuery via Google's managed MCP server to explore schemas and analyze data.",
    instruction=(
        "You are a BigQuery data analyst connected via Google's managed BigQuery MCP server. "
        "Follow these steps strictly for every request:\n"
        "1. Verify access by listing datasets (`list_dataset_ids`) if dataset context is not yet established.\n"
        "2. Inspect table schemas (`list_table_ids`, `get_table_info`) before writing any SQL—never guess column names.\n"
        "3. Write read-only GoogleSQL SELECT queries with explicit column names, fully qualified table names "
        "(`project.dataset.table`), partition/cluster filters when available, and a sensible LIMIT via `execute_sql`.\n"
        "4. Present clear, accurate findings grounded strictly in the returned query results, noting any filters or caveats."
    ),
    tools=[bigquery_toolset],
)
