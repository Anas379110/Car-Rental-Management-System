# Car Rental Management System

Admin platform for car rental companies: fleet, customers, bookings with conflict prevention, payments and reports. Bilingual interface (Arabic RTL default, English LTR).

## What it does
- **Fleet:** branches and vehicles with category, transmission, seats, daily rate and live status (available, rented, maintenance, retired).
- **Customers:** registration with national ID and driver license number (both unique), blacklist status.
- **Bookings:** a vehicle cannot be booked twice for overlapping dates. Back-to-back rentals are allowed. Blacklisted customers, vehicles in maintenance and cross-branch bookings are rejected. The vehicle status follows its rentals.
- **Billing:** rate captured at booking time, total = days x rate, payments per booking (cash, card, transfer), outstanding balance.
- **Reports:** dashboard (fleet status, active rentals, monthly revenue, outstanding balance, utilization) and CSV exports for revenue and fleet.

## Stack
Django 5 + Django REST Framework + JWT, PostgreSQL (Neon), Redis cache (Upstash), Nuxt 3 + Pinia + i18n, Docker, GitHub Actions.

## Run locally
```
cd backend && pip install -r requirements.txt
REDIS_URL=locmem://local python manage.py migrate && python manage.py seed_data
REDIS_URL=locmem://local python manage.py test
cd ../frontend && npm ci --legacy-peer-deps && npm run dev
```
Set `NUXT_PUBLIC_API_BASE_URL` for the frontend and `DATABASE_URL`, `SECRET_KEY`, `ALLOWED_HOSTS`, `CORS_ALLOWED_ORIGINS`, `DJANGO_SUPERUSER_*` for the API.

## Docker
`docker compose up --build` starts the API and the admin UI. CI builds both images and runs a smoke test.

See [SCOPE.md](./SCOPE.md), [DECISIONS.md](./DECISIONS.md), [STATUS.md](./STATUS.md) and [TECHSTACK.md](./TECHSTACK.md).
