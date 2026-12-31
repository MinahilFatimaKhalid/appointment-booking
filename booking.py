"""SQLite booking storage with atomic slot reservation."""
import sqlite3
from contextlib import closing


class SlotTaken(Exception):
    """A provider already has a booking for this slot."""


class BookingStore:
    def __init__(self, database):
        self.database = database
        with closing(sqlite3.connect(database)) as db, db:
            db.execute("""
                CREATE TABLE IF NOT EXISTS bookings (
                    id INTEGER PRIMARY KEY,
                    provider TEXT NOT NULL,
                    starts_at TEXT NOT NULL,
                    customer TEXT NOT NULL,
                    UNIQUE (provider, starts_at)
                )
            """)

    def reserve(self, provider, starts_at, customer):
        from datetime import datetime, timezone

        provider, customer = provider.strip(), customer.strip()
        start = datetime.fromisoformat(starts_at)
        if not provider or not customer or start.utcoffset() is None:
            raise ValueError("Provider, customer and a timezone-aware start are required")
        timestamp = start.astimezone(timezone.utc).isoformat()
        with closing(sqlite3.connect(self.database)) as db, db:
            cursor = db.execute("""
                INSERT INTO bookings(provider, starts_at, customer)
                VALUES (?, ?, ?) ON CONFLICT(provider, starts_at) DO NOTHING
            """, (provider, timestamp, customer))
            if cursor.rowcount != 1:
                raise SlotTaken(f"{provider} is booked at {timestamp}")
            return cursor.lastrowid
