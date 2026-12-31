# Appointment Booking

A local web demo for reserving provider appointments. The browser form calls a Python HTTP API, and SQLite enforces one reservation per provider and UTC start time, including concurrent requests.

## Run locally

1. Install Python 3.11 or later.
2. From this directory, run `python app.py`.
3. Open http://127.0.0.1:8000 and book a slot.
4. Submit the same provider and time again to see the conflict response.

Run the storage tests with `python -m unittest -v`. Run a repeatable HTTP integration check with `python check_http.py`.

The demo binds to loopback and stores data in a local SQLite file. It models discrete start times. Authentication, provider availability windows, cancellation, and deployment are outside this demo. Use sample names.

