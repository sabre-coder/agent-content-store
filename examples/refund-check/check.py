"""Run the booking example and three regression cases in memory. Standard library only."""
import json
from pathlib import Path
import sqlite3

ROOT = Path(__file__).resolve().parent


def verify():
    expected = json.loads((ROOT / 'expected.json').read_text(encoding='utf8'))
    query = (ROOT / 'summary.sql').read_text(encoding='utf8')
    db = sqlite3.connect(':memory:')
    db.row_factory = sqlite3.Row
    try:
        db.execute('PRAGMA foreign_keys = ON')
        db.executescript((ROOT / 'booking.sql').read_text(encoding='utf8'))
        if db.execute('PRAGMA foreign_key_check').fetchall():
            raise ValueError('Broken fixture reference')
        naive = db.execute('SELECT COUNT(*), SUM(b.total_cents) FROM bookings b '
                           'JOIN payments p ON b.booking_id = p.booking_id').fetchone()
        if tuple(naive) != (3, 10000):
            raise ValueError('The example no longer reproduces the duplicate join')

        def compare(rows, label):
            result = [dict(row) for row in db.execute(query)]
            if result != rows:
                raise ValueError(label + ' differs from expected result: ' + str(result))
            print('PASS', label)

        compare(expected, '2 bookings, 2 confirmed seats, 5000 net USD cents')
        db.execute("UPDATE payments SET status='failed' WHERE payment_id='p1005'")
        compare([dict(expected[0], refunded_cents=0, net_cents=7500)], 'ignore a failed refund')
        db.rollback()
        db.execute("DELETE FROM payments WHERE booking_id='b1001'")
        compare([dict(expected[0], charged_cents=2500, net_cents=0)], 'keep bookings with no payments')
        db.rollback()
        db.execute("UPDATE payments SET amount_cents=2000 WHERE payment_id='p1001'")
        db.execute("INSERT INTO payments VALUES ('p1006','b1001','charge','succeeded',3000,NULL,'2026-08-18T10:05:59Z')")
        compare(expected, 'split a charge without counting seats twice')
    finally:
        db.close()


if __name__ == '__main__':
    verify()
