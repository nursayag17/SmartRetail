# SmartRetail | FBIS Final Exam

[Open SmartRetail](https://smartretail.up.railway.app) · [Slides](submission/SmartRetail_Presentation.pdf) · [Team roles](submission/Team_Contribution.docx)

SmartRetail is an academic pilot for one SMALL supermarket. A single SQLite database connects checkout, stock, suppliers, CRM, order tracking, the dashboard and a demand forecast. Use fictional information. All payments are simulated.

## Try the hosted website

Choose **ENG**, **РУС** or **ҚАЗ**. Select **Create account**, enter a fictional name, unique test email and password, then add a product and complete test checkout. Open **My orders** to track delivery. New customers pay standard prices. Hosted staff and manager access is arranged privately by the team.

## Run the full demo locally

Extract the ZIP, open a terminal in the folder containing `app.py` and run `python3 app.py` on macOS or Linux, or `py app.py` on Windows. Python 3.10 or newer is sufficient. The first run creates a database with 24 products, 24 customers, 24 suppliers and 112 historical orders.

Open [localhost](http://127.0.0.1:8000) in three separate browser profiles. Select **ENG**. The local test logins are `customer` (Loyal), `staff` and `manager`. Their **local-only** password is `Demo1234!`. Use one server for all three sessions.

## Quick live-demo test

1. **Manager** — Open Overview and note the four figures. On a fresh database, Inventory shows six units of whole milk and a threshold of five.
2. **Customer** — Search for **milk** and add one unit. The 10% loyalty discount reduces 620 KZT to 558 KZT. Enter a fictional address, pay in test mode and note the order number.
3. **Manager** — Refresh Overview. Revenue rises by 558 KZT. Orders, units sold and low-stock products each rise by one. Open CRM to find the purchase and discount. In Supply chain, order the suggested 30 units of milk.
4. **Staff** — Advance the order through Packing, Out for delivery and Delivered. Refresh customer tracking after each step. Receive the supply order and verify that stock reaches 35 and the alert clears.
5. **Manager** — Open AI forecast and select milk. Linear regression uses 28 complete days to estimate demand for seven days. Today's sale enters the history tomorrow. Training MAE measures fit on past data.

For a fresh rehearsal, extract the ZIP into a new folder and stop the previous server with Ctrl+C. Existing and hosted databases may have different stock levels. Run `python3 -m unittest -v test_system` (Windows `py -m unittest -v test_system`) for eight tests with isolated databases.

## Proposed team roles

| Member | Responsibility |
|---|---|
| Sailau Altynay | Business case, competitors, rollout and presentation |
| Aman Adelya | E-commerce, customer experience and CRM |
| Aman Yenglik | Business intelligence and dashboard validation |
| Kuzembayev Olzhas | AI demand forecast and model evaluation |
| Ayaganov Nursultan | Database, ERP, supply chain and deployment |

See [the ten-minute rehearsal plan](DEFENSE.md) and [photo credits](PRODUCT_PHOTOS.md).
