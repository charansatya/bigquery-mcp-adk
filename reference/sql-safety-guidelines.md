# Safe Schema Discovery & Cost-Aware GoogleSQL Guidelines

Follow this workflow whenever querying BigQuery via MCP tools (`list_dataset_ids`, `get_dataset_info`, `list_table_ids`, `get_table_info`, `execute_sql`):

## 1. Schema-First Discovery

Never guess dataset names, table names, or column identifiers:
1. Call `list_dataset_ids` to enumerate accessible datasets in the project.
2. Call `list_table_ids` on the target dataset to list available tables and views.
3. Call `get_table_info` on candidate tables to inspect exact column names, types, descriptions, partitioning fields, and clustering keys.

## 2. Read-Only, Cost-Aware SQL Rules

When generating SQL for `execute_sql`:
- **Read-only by default:** Use standard GoogleSQL `SELECT` statements only. Do not issue `INSERT`, `UPDATE`, `DELETE`, `DROP`, `CREATE`, or `ALTER` statements unless explicitly requested and authorized.
- **Fully qualify tables:** Always reference tables as `` `project_id.dataset_id.table_id` ``.
- **Avoid `SELECT *`:** Project only the specific columns needed to answer the question—BigQuery charges by bytes scanned per column.
- **Filter on partition/cluster columns:** If `get_table_info` shows time-unit or integer-range partitioning, include a `WHERE` predicate on the partition column.
- **Bound exploratory queries:** Add `LIMIT 100` (or smaller) during initial data inspection or sampling.

## 3. Output Synthesis Standards

- State the exact fully qualified table(s) queried and any time range or filter predicates applied.
- Present key metrics and comparisons in clean Markdown tables or concise bullet points.
- Explicitly note caveats such as `NULL` handling, partial day/month buckets, or row limits.
