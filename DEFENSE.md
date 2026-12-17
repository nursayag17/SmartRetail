# Ten-minute team defense (English)
Practice with a clean database. Each person should actually test, understand and be able to modify their part. The five-person team is approved. Use three browser profiles on the same database for the live demonstration.

| Time | Proposed speaker | What to show / say |
|---|---|---|
| 0:00–1:15 | Sailau Altynay | Slides 1–3: SMALL, three case problems, MagnumGO and Arbuz.kz, proposed integrated advantage, 12-month pilot budget. |
| 1:15–3:00 | Ayaganov Nursultan | Shared SQLite schema and milk opening stock of six. Explain atomic stock update and payments; supply alerts, lead time, reorder. |
| 3:00–4:45 | Aman Adelya | In the customer session, browse, add milk, show 10% promotion, pay 558 KZT; order ID and tracking. |
| 4:45–6:15 | Ayaganov Nursultan + Aman Adelya | Manager refreshes stock and reorders; staff moves order through packing, dispatch, delivery and receives stock. Customer refreshes tracking. |
| 6:15–7:30 | Aman Yenglik | Show four updated KPI values and decisions, plus CRM history. |
| 7:30–8:30 | Kuzembayev Olzhas | Fit a demand forecast and explain history, time index, regression, clipping and training MAE. |
| 8:30–10:00 | All | Questions and cross-role explanation. |

## Likely questions and short answers
**Why one database?** Each module reads the same transactional records; the checkout updates stock and the dashboard and CRM read those records directly.

**How do you avoid overselling?** `BEGIN IMMEDIATE` serializes writers; `UPDATE stock ... WHERE qty >= requested` must update one row per item. Any failure rolls back the entire transaction.

**How do roles work?** Sessions store a random token linked to a user. Every protected route checks the role on the server. Customer order detail also verifies ownership. Passwords are PBKDF2 hashed and forms have CSRF tokens.

**What is ERP in this project?** Integrated master data, orders, stock, payments and procurement records. A new paid order updates the same inventory used by staff and managers.

**What is the CRM feature?** A directory with three customer groups and each customer's orders. Loyal customers automatically receive 10% off at checkout; regular and new customers pay standard prices.

**What is the reorder formula?** If stock is at or below the threshold, reorder target minus current stock. The supplier lead time sets the expected arrival date. Pending reorders are protected against duplication. Receipt increases stock once.

**What is AI here?** Supervised regression using day index as the input and units sold as the target. It estimates a line by least squares and extrapolates seven days. Synthetic history and training error do not establish real forecast accuracy.

**How would you deploy it commercially?** Pilot with a production database/server, TLS, stronger account administration, real payment integration, data protection, monitoring and staff training. The slides contain estimated pilot costs, not a vendor quotation.

**What advantage does the system offer?** It links customer purchases directly to stock alerts, manager decisions and forecasts. Competitor internal capabilities are not public, so we make no claims that competitors lack equivalent features.

**How can you change another part?** Examples: edit a seed product in `store.py`, change the loyalty rate in `quote`, edit dashboard KPI wording in `app.py`, change layout in `static/style.css`. Coordinate schema/data changes and rerun tests.
