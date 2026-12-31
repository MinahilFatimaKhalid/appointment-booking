import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from booking import BookingStore, SlotTaken


class BookingTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.store = BookingStore(Path(directory.name) / "bookings.db")

    def test_same_slot_in_two_timezones(self):
        self.store.reserve("provider", "2030-03-01T09:00:00+05:00", "first")
        with self.assertRaises(SlotTaken):
            self.store.reserve("provider", "2030-03-01T04:00:00Z", "second")

    def test_concurrent_requests(self):
        def reserve(customer):
            try:
                self.store.reserve("provider", "2030-03-01T04:00:00Z", customer)
            except SlotTaken:
                return False
            return True

        with ThreadPoolExecutor(max_workers=4) as pool:
            self.assertEqual(sum(pool.map(reserve, ["a", "b", "c", "d"])), 1)

    def test_rejects_naive_datetime(self):
        with self.assertRaises(ValueError):
            self.store.reserve("provider", "2030-03-01T04:00:00", "customer")
