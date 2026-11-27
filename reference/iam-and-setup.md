# GCP Setup, IAM Permissions & Troubleshooting

## 1. Enable Required Google Cloud APIs

Run these commands against your target billing/query project (`$PROJECT_ID`):

```bash
export PROJECT_ID="your-gcp-project-id"

# Enable standard BigQuery API
gcloud services enable bigquery.googleapis.com --project="$PROJECT_ID"

# Enable Google's managed BigQuery MCP server endpoint
gcloud beta services mcp enable bigquery.googleapis.com --project="$PROJECT_ID"
```

## 2. Required IAM Roles

Grant these roles to the authenticating principal (your user account for local development, or the runtime service account in Cloud Run / Agent Engine):

| IAM Role | Purpose |
| :--- | :--- |
| `roles/mcp.toolUser` | Required to invoke Google's managed MCP server tools |
| `roles/bigquery.jobUser` | Required to create and execute BigQuery query jobs |
| `roles/bigquery.dataViewer` | Required to inspect dataset/table metadata and read table rows |

Example grant command:

```bash
PRINCIPAL="user:you@example.com"

gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="$PRINCIPAL" --role="roles/mcp.toolUser"

gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="$PRINCIPAL" --role="roles/bigquery.jobUser"

gcloud projects add-iam-policy-binding "$PROJECT_ID" \
  --member="$PRINCIPAL" --role="roles/bigquery.dataViewer"
```

## 3. Local Authentication (ADC)

For local development in Cursor:

```bash
gcloud auth application-default login
gcloud auth application-default set-quota-project "$PROJECT_ID"
```

## 4. Troubleshooting Common Errors

- **`401 Unauthenticated`**:
  - ADC credentials are missing or expired (ADC access tokens expire after 60 minutes).
  - Re-run `gcloud auth application-default login` and restart the ADK session.
- **`403 Permission Denied`**:
  - Verify `gcloud beta services mcp enable bigquery.googleapis.com` was run on the exact project in `x-goog-user-project`.
  - Verify all three IAM roles (`roles/mcp.toolUser`, `roles/bigquery.jobUser`, `roles/bigquery.dataViewer`) are bound on that project.
  - Ensure the `x-goog-user-project` header is present and non-empty.
- **`404 Not Found` or Connection Error**:
  - Confirm endpoint URL is `https://bigquery.googleapis.com/mcp`.
  - Confirm `google-adk[mcp]` is installed in the active Python virtual environment.
