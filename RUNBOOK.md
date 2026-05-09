# Runbook: IT Ops Performance Insights

## Ingestion Schedule

- Run `python -m app.etl.ingest` daily at 6 AM via cron/Windows Task Scheduler.
- Ingests data from Jira, ServiceNow, MS Graph, GitHub.
- Logs to console; monitor for errors.

## Troubleshooting

- If API calls fail, check `.env` credentials and network connectivity.
- For SSL issues, ensure certificates are up to date.
- Database issues: delete `it_ops_insights.db` and re-run ingest.

## Data Dictionary

- `dim_employee`: Employee details.
- `dim_ticket`: Ticket metadata.
- `fact_tickets_daily`: Daily ticket facts.
- `fact_workload_daily`: Daily workload facts.
- `fact_backlog_daily`: Daily backlog facts.