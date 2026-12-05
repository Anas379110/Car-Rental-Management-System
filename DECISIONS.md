# Decisions

- Booking windows are [start, end): a rental ending on a day does not block a new rental starting that day.
- The daily rate is copied onto the booking so later price changes do not alter existing totals.
- Vehicle status is derived from bookings covering today, except maintenance and retired, which are set manually.
- Utilization = rentals active today / vehicles that are neither retired nor in maintenance.
- Admin-only API (JWT, staff users). Business endpoints return 401 without a token.
- One free Upstash Redis database is shared across projects, isolated by key prefix.
