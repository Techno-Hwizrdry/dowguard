# API Rate Limits

The Starter plan allows 10 requests per second per API key.  Pro allows 100 requests per second.  Enterprise allows 1,000 requests per second and can request higher limits.

Requests over the limit receive HTTP status 429 with a Retry-After header.  Clients should use exponential backoff starting at 1 second.

Bulk export endpoints have a separate limit of 5 concurrent jobs per account.  The query endpoint times out after 120 seconds; long queries should use the asynchronous jobs API instead.
