# Data Retention Policy

Raw event data is retained for 13 months and then deleted.  Aggregated reports are retained for 7 years to meet financial audit requirements.

Application logs are kept for 90 days.  Security audit logs are kept for 2 years and are stored in a write-once bucket.

When a customer closes an account, their data is deleted within 30 days, except for invoices, which are retained for 7 years.  Backups are encrypted and expire after 35 days, so deleted data disappears from backups within 35 days of deletion.
