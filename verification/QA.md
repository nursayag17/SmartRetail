# Final Exam Checklist — 16 December 2026

10 of 12 items verified. Eight automated tests passed in [the test log](final_exam_tests.log). Run `python3 -m unittest -v test_system` from the project root. HTTP tests use temporary SQLite databases and separate sessions. Production data was untouched.

- [x] 1. Register a customer, reject duplicate registration and sign in again. Customer count rose from 24 to 25.
- [x] 2. Add milk to the cart and confirm test checkout. The Loyal scenario recorded a 558 ₸ payment.
- [x] 3. Verify stock directly in SQLite. Milk fell from 6 to 5.
- [x] 4. Confirm milk first appears in the active alerts at threshold 5. The earlier purchase history is separate.
- [x] 5. Verify a suggestion of 30 units for milk. Receiving replenishment brought stock to 35 and cleared its alert.
- [x] 6. Staff advanced the paid order through Packing → Out for delivery → Delivered. Customer tracking showed each change.
- [x] 7. Match all four dashboard values to database metrics after checkout.
- [x] 8. Run the milk forecast. Compare seven displayed estimates to an independent linear regression on the same 28 days.
- [x] 9. Verify Loyal discount of 62 ₸ on 620 ₸. Regular customer discount was zero.
- [x] 10. Check RU, KK and EN registration, search, language persistence and purchase flow across language changes.
- [ ] 11. Physical phone required. Open [SmartRetail](https://smartretail.up.railway.app), use fictional data, switch language, browse, add an item, test checkout and track it. Record phone, browser and outcome. A test order changes the hosted inventory.
- [ ] 12. The presentation has exactly three slides covering SMALL and three problems, MagnumGO and Arbuz.kz, and a 12-month rollout with 6M ₸ and training. README updated. Five names and verified contributions are pending in the team document.

## Dashboard evidence

| Metric | Before | After |
|---|---:|---:|
| Revenue, ₸ | 693,469 | 694,027 |
| Paid orders | 112 | 113 |
| Units sold | 642 | 643 |
| Low-stock products | 2 | 3 |

## AI demonstration

Manager → AI forecast → Whole milk → Run forecast. Daily expected units were 0.76, 0.74, 0.72, 0.71, 0.69, 0.67 and 0.65. The model projected 4.9 units over seven days. Training MAE was 1.34 units. Today's order affects the dashboard immediately after refresh and enters the forecast history the next day.

## Mobile layout evidence

Chrome rendered local pages in a 390 × 844 frame with no horizontal page overflow or missing images. [Registration](final_register.png) · [Catalog](final_shop.png) · [Cart](final_cart.png) · [Tracking](final_order.png)

## Rehearsal

Local milk stock was already 4 at inspection. Use the [fresh rehearsal database instructions](../README.md#quick-live-demo-test) to reproduce the transition from 6 to 5 without resetting existing orders.
