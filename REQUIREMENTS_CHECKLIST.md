# Requirements cross-check
Source: Final Exam Requirements.docx (provided by instructor). This is a preparation checklist, not a grade guarantee.

| Criterion | Implementation / verification |
|---|---|
| One working system | Python HTTP server; single SQLite database, shared by all views. |
| Core data/ERP (10 with process/supply) | 24+ records each for customers/products/suppliers/stock, 112 orders; atomic stock and paid sales update; tested. |
| Main process | Placed → Paid → Packing → Out for delivery → Delivered; persisted timeline; tested. |
| Supply chain | Low-stock threshold, target-based reorder quantity, supplier list with lead times, purchase order/receipt; tested. |
| CRM/customer side (7) | 3 segments, per-customer order history, 10% Loyal promo; tested. |
| E-commerce | Search/filter, cart, quantity editing, test checkout, tracking; responsive layout. |
| Login | Customer, Staff, Manager have distinct routes; server-side checks tested. |
| BI and AI (7) | Four live KPIs with decision notes, per-product 7-day ML forecast; tested. |
| Business slides (5) | Exactly 3 slides: company + problems; competitors; 12-month plan + estimate + training. |
| Live demo/questions (8) | Practice scenario in README and DEFENSE.md; actual defense remains team's responsibility. |
| Teamwork/peer rating (3) | One-page contribution template; fill with actual names and verified contributions for the five approved members. |
| Main table data | All core tables have ≥20 synthetic records; tested. |
| Deliverables | Working system, README, 3-slide PPTX, one-page editable team contribution template. |

No public deployment or long written report is required by the supplied instructions. The team should still check on the actual defense laptop and phone and confirm any instructor-specific submission rules.
