# billing-api

Request handlers for a multi-tenant invoicing service. Each user belongs to one tenant. Tenants don't trust each other, and anyone can sign up for a tenant.

`createApp({ config, db })` returns `{ handle(request) }`. The hosting layer turns HTTP requests into plain objects and calls `handle`.

A payment provider calls `POST /webhooks/payments` when an invoice is paid.

Run the tests with `npm test`.
