# A refund that turns two bookings into three

A cancelled $25 booking has a successful charge and a full refund. When you join bookings to payments and sum the original booking values, you count that booking twice. This example reproduces the reporting error with eight fictional records.

| What the report shows | Result |
| --- | ---: |
| Rows after a direct join | 3 |
| Actual bookings | 2 |
| Sum of booking values after that join | $100 |
| Original booking values counted once | $75 |
| Successful refunds | $25 |
| Net received | $50 |

All amounts in the table are fictional US dollars. The files use integer cents.

## Try the regression test

Run `python3 -I -B check.py` from this directory. It uses only the standard library and an in-memory SQLite database. Four checks cover the original result, a failed refund, a booking with no payments, and a charge split across two payments.

Or load `booking.sql` into a fresh, empty SQLite database. This deliberately incorrect query sums a booking once for every matching payment.

```sql
SELECT COUNT(*) AS joined_rows, SUM(b.total_cents) AS repeated_cents
FROM bookings b JOIN payments p ON p.booking_id = b.booking_id;
```

Now run [summary.sql](summary.sql). It aggregates payments by booking before joining and reports the expected totals in [expected.json](expected.json). Confirmed bookings alone consume seats. All original booking amounts, including cancellations, are counted in the original booking value column. Only successful charge and refund records contribute to net receipts.

The downloadable archive also contains a ready-to-query SQLite file, the data as JSON and four CSV files. An empty CSV field represents a null. Timestamps are UTC. The sample omits other bookings, so do not infer full event availability from it.

## Use and support

These eight previously published preview records are [CC0](https://creativecommons.org/publicdomain/zero/1.0/). The supporting code is MIT licensed. This example has no checkout, uploads or live payment data. Use and modify it freely.

If this helped you catch an error or saved you time, you can [pay what it was worth](https://github.com/sabre-coder/agent-content-store#support). Support is optional. No payment unlocks another file or reopens the retired shop.
