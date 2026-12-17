# Deploy SmartRetail on Railway

Academic demo only. No real customer addresses or payment information. The hosted app is not a production retail system. The three role passwords are not displayed online. Only the 24 seeded customer accounts share the customer-role password. Registered customers keep individual passwords. The seeded accounts use synthetic data, so give credentials only to the instructor and team; use fictional data exclusively. Local mode binds to loopback only.

1. Create a private GitHub repository, and upload the contents of this SmartRetail folder (Dockerfile and railway.toml at repository root).
2. Sign in to https://railway.com and create a project from the GitHub repository. Approve repository access.
3. Add a volume attached to the SmartRetail service and set its mount path to `/data`. Use one replica only. The SQLite database is created automatically on the volume; do not delete it between deploys.
4. In service Variables, set three different strong passwords (at least 12 characters each): `SMARTRETAIL_CUSTOMER_PASSWORD`, `SMARTRETAIL_STAFF_PASSWORD`, `SMARTRETAIL_MANAGER_PASSWORD`. Do not commit passwords. The Dockerfile sets `SMARTRETAIL_PUBLIC=1` and `SMARTRETAIL_DB=/data/smartretail.sqlite3`. Railway supplies `PORT` (if absent the app defaults to 8000).
5. Deploy/redeploy after saving variables and attaching the volume. The `/health` endpoint should return 200. In service Settings → Networking → Public Networking, generate a public domain. Open the actual HTTPS URL.
6. Check customer, staff and manager accounts using their respective passwords. Test the business story in README with separate browser sessions, then redeploy and confirm the order is still present. Never use the local reset script against the hosted volume unless intentionally deleting demo changes.
7. Add the actual live URL to README and share credentials privately. Check current plan limits and costs in Railway before deploying; no cloud resources have been created by this archive. Keep the local copy for offline defense.

Local test: `python3 test_system.py`. For hosted deployment, the application runs as a single demo service behind Railway HTTPS; Python's built-in HTTP server is not recommended for production. No uptime or live deployment is claimed until the remote service is verified.
