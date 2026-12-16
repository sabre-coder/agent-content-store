"""Rebuild the public sample from the pinned CC0 rows. No private product directory is read."""
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import sqlite3
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
DIGEST = "5fdd9b620a985530ae181fb3d2fa5be789ccdaa84da875e98ea5add74259a1e2"
SCHEMA = """-- Booking Demo v1, eight public CC0 preview rows. Load into an empty SQLite database.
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
"""


def build(output):
    raw = json.loads((REPO / 'example-catalog.json').read_text(encoding='utf8'))
    product = next(p for p in raw['products'] if p['id'] == 'booking-demo-v1')
    preview = product['preview']['preview']
    tables = preview['tables']
    data = json.dumps(tables, sort_keys=True, separators=(',', ':')).encode()
    if preview['licence'] != 'CC0-1.0' or sha256(data).hexdigest() != DIGEST:
        raise ValueError('Only the eight verified public preview records can be packed')
    files = {'booking.json': (json.dumps(tables, indent=2) + '\n').encode()}
    with TemporaryDirectory() as temp:
        database = Path(temp) / 'booking.sqlite3'
        db = sqlite3.connect(database)
        try:
            queries = [SCHEMA]
            db.executescript(SCHEMA)
            for table in ('customers', 'events', 'bookings', 'payments'):
                columns = [row[1] for row in db.execute('PRAGMA table_info(' + table + ')')]
                stream = io.StringIO()
                writer = csv.DictWriter(stream, fieldnames=columns)
                writer.writeheader()
                for row in tables[table]:
                    writer.writerow(row)
                    quoted = [db.execute('SELECT quote(?)', (row[col],)).fetchone()[0] for col in columns]
                    sql = 'INSERT INTO ' + table + ' VALUES (' + ', '.join(quoted) + ');'
                    db.execute(sql)
                    queries.append(sql + '\n')
                files[table + '.csv'] = stream.getvalue().encode()
            db.commit()
            queries.append('COMMIT;\n')
            db.row_factory = sqlite3.Row
            summary = (HERE / 'summary.sql').read_text(encoding='utf8')
            expected = json.loads((HERE / 'expected.json').read_text(encoding='utf8'))
            if [dict(row) for row in db.execute(summary)] != expected:
                raise ValueError('Summary mismatch')
        finally:
            db.close()
        files['booking.sqlite3'] = database.read_bytes()
        files['booking.sql'] = ''.join(queries).encode()
    if '--refresh-sql' in sys.argv[1:]:
        (HERE / 'booking.sql').write_bytes(files['booking.sql'])
    if files['booking.sql'] != (HERE / 'booking.sql').read_bytes():
        raise ValueError("Checked-in example does not match public sample")
    for name in ('summary.sql','expected.json','check.py','README.md'):
        files[name] = (HERE / name).read_bytes()
    files['LICENSE'] = (REPO / 'LICENSE').read_bytes()
    files['SHA256SUMS'] = ''.join(sha256(files[k]).hexdigest() + '  ' + k + '\n'
                                 for k in sorted(files)).encode()
    with ZipFile(output, 'x') as archive:
        for name in sorted(files):
            archive.writestr(ZipInfo(name, (2026,12,16,0,0,0)),files[name])


if __name__ == '__main__':
    if len(sys.argv) not in (2,3) or (len(sys.argv)==3 and sys.argv[2] != '--refresh-sql'):
        raise SystemExit("Usage: python3 pack.py FILE.zip [--refresh-sql]")
    build(Path(sys.argv[1]))
