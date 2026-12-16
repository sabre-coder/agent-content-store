-- Booking Demo v1, eight public CC0 preview rows. Load into an empty SQLite database.
PRAGMA foreign_keys = ON;
BEGIN;
CREATE TABLE customers (
  customer_id TEXT PRIMARY KEY, display_name TEXT, email TEXT, created_at TEXT
);
CREATE TABLE events (
  event_id TEXT PRIMARY KEY, title TEXT, starts_at TEXT, venue TEXT,
  capacity INTEGER, price_cents INTEGER, currency TEXT
);
CREATE TABLE bookings (
  booking_id TEXT PRIMARY KEY, customer_id TEXT REFERENCES customers(customer_id),
  event_id TEXT REFERENCES events(event_id), seats INTEGER, status TEXT,
  unit_price_cents INTEGER, total_cents INTEGER, created_at TEXT, cancelled_at TEXT
);
CREATE TABLE payments (
  payment_id TEXT PRIMARY KEY, booking_id TEXT REFERENCES bookings(booking_id),
  kind TEXT, status TEXT, amount_cents INTEGER,
  parent_payment_id TEXT REFERENCES payments(payment_id), occurred_at TEXT
);
INSERT INTO customers VALUES ('cust_01', 'Ari Fern', 'ari.fern@example.com', '2026-08-01T09:00:00Z');
INSERT INTO customers VALUES ('cust_04', 'Dara Moss', 'dara.moss@example.com', '2026-08-01T09:00:00Z');
INSERT INTO events VALUES ('evt_100', 'Pocket Planetarium', '2026-09-14T18:00:00Z', 'Lantern Hall', 5, 2500, 'USD');
INSERT INTO bookings VALUES ('b1001', 'cust_01', 'evt_100', 2, 'confirmed', 2500, 5000, '2026-08-18T10:00:00Z', NULL);
INSERT INTO bookings VALUES ('b1004', 'cust_04', 'evt_100', 1, 'cancelled', 2500, 2500, '2026-08-18T10:00:00Z', '2026-08-19T12:00:00Z');
INSERT INTO payments VALUES ('p1001', 'b1001', 'charge', 'succeeded', 5000, NULL, '2026-08-18T10:05:00Z');
INSERT INTO payments VALUES ('p1004', 'b1004', 'charge', 'succeeded', 2500, NULL, '2026-08-18T10:05:00Z');
INSERT INTO payments VALUES ('p1005', 'b1004', 'refund', 'succeeded', 2500, 'p1004', '2026-08-19T12:10:04Z');
COMMIT;
