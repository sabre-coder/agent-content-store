-- Aggregate payments once per booking before summing seats and booking value.
-- The sample has one event. Prices are integer USD cents.
WITH ledger AS (
    SELECT booking_id,
           SUM(CASE WHEN status = 'succeeded' AND kind = 'charge' THEN amount_cents ELSE 0 END) AS charged,
           SUM(CASE WHEN status = 'succeeded' AND kind = 'refund' THEN amount_cents ELSE 0 END) AS refunded
    FROM payments
    GROUP BY booking_id
)
SELECT e.event_id, e.currency,
       COUNT(b.booking_id) AS bookings,
       SUM(CASE WHEN b.status = 'confirmed' THEN b.seats ELSE 0 END) AS confirmed_seats,
       COALESCE(SUM(b.total_cents), 0) AS original_booking_cents,
       COALESCE(SUM(l.charged), 0) AS charged_cents,
       COALESCE(SUM(l.refunded), 0) AS refunded_cents,
       COALESCE(SUM(l.charged - l.refunded), 0) AS net_cents
FROM events e
LEFT JOIN bookings b ON b.event_id = e.event_id
LEFT JOIN ledger l ON l.booking_id = b.booking_id
GROUP BY e.event_id, e.currency
ORDER BY e.event_id;
