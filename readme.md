# SubTrack

SubTrack is a Flask web application for recording subscriptions, recurring billing details, and costs. Registered users store their data in PostgreSQL and choose a profile currency at registration. Visitors can also try a demo whose data is held in the Flask session.

This is a portfolio project, not a production-ready subscription or payment service. It does not process payments or send billing reminders, and it keeps no payment history.

## Screenshots

### Home page

![SubTrack Home](static/images/home.png)

### Subscription dashboard

![SubTrack Subscriptions](static/images/my_subscriptions.png)

### Spending overview

![SubTrack Spending](static/images/total_spending.png)

## Features

- Register, log in, and manage an account, including a profile currency chosen at registration.
- Create, view, edit, and delete subscriptions.
- Record service, plan, price, category, billing cycle, start date, duration, auto-renew setting, and notes.
- Show per-currency spending totals, a monthly estimate, and a yearly projection for each currency in use.
- Show the next payment per subscription, rolled forward to the next occurrence and flagged when it is due within seven days.
- The profile page shows only the account's currency: total spending, subscription count, next payment, category breakdown, and upcoming renewals, with a control to change the profile currency.
- Search subscriptions by service and filter by category.
- Sort table columns in the browser with a sortable, keyboard-accessible header; the sort order is kept in the URL.
- Export the current subscription list as CSV.
- Inline form validation errors, preserved input, show/hide password, and contextual back navigation.
- Try subscription CRUD operations in demo mode without writing demo records to PostgreSQL. The demo starts with two sample subscriptions, is limited to three, and resets after 30 minutes of inactivity.
- Empty states, flash messages that can be dismissed, a 404 page, and favicon.

Supported currencies are EUR, USD, and GBP. Supported billing intervals are days, weeks, months, and years.

## Technology

- Python and Flask
- PostgreSQL and SQLAlchemy Core (the project does not use the SQLAlchemy ORM)
- Flask-WTF and WTForms
- Flask-Limiter
- Jinja2, HTML, CSS, and JavaScript
- pytest

## Project layout

```text
config/       Environment-based settings
db/           SQLAlchemy Core tables, engine, queries, and table creation
forms/        Authentication, profile-currency, and subscription forms
security/     Password helpers, route decorators, limiter, and ID generation
services/     Billing calculations, profile/dashboard summaries, and demo-session setup
static/       CSS, JavaScript, images, and video
templates/    Jinja templates
tests/        Automated tests
main.py       Flask app and route handlers
requirements.txt
```

## Setup

Requirements: Python 3.10 or later and a PostgreSQL server.

1. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   On macOS or Linux, activate it with `source .venv/bin/activate`.

2. Install the project dependencies:

   ```bash
   python -m pip install -r requirements.txt
   ```

3. Create a PostgreSQL database, for example `subtrack`.

4. Create a `.env` file in the project root:

   ```env
   DB_URL=postgresql+psycopg2://username:password@localhost:5432/subtrack
   SECRET_KEY=replace-with-a-long-random-secret
   ```

   Replace the example credentials. Keep `.env` private and out of version control.

5. Create the tables and start the development server from the project root:

   ```bash
   python -m db.create_table
   python main.py
   ```

   The development server prints its local address, normally `http://127.0.0.1:5000`.

### Upgrading an existing database

`db.create_table` only creates missing tables; it does not add columns to tables that already exist. If the database was created before the profile currency was introduced, add the column once:

```sql
ALTER TABLE subscription_users
ADD COLUMN IF NOT EXISTS currency VARCHAR(3) NOT NULL DEFAULT 'EUR';
```

Existing accounts receive `EUR`, which they can change on the profile page.

The application sets the session cookie's `Secure` flag, so browsers only send it over HTTPS. Local HTTP development may therefore not retain login or demo sessions. Use HTTPS locally or configure this flag appropriately for a local-only development environment. Do not disable secure cookies in an HTTPS deployment.

## Database tables

The app creates two tables through `db/create_table.py`:

### `subscription_users`

Stores a unique username, a Werkzeug password hash, the account's profile currency (default `EUR`), and the account creation timestamp.

### `subscriptions`

Stores the owning user ID, service and plan details, price and currency, category, billing cycle, start and calculated payment dates, duration, auto-renew value, notes, and creation/update timestamps. Each subscription references its owner in `subscription_users`.

The profile currency and a subscription's currency are separate: the profile currency decides what the profile shows and what new subscriptions use, while each subscription keeps the currency its price was recorded in.

## Billing behavior

`services/billing.py` contains the calculations:

- The next payment is the start date plus the billing duration. For display, `upcoming_payment()` advances that date until it is today or later; the stored value is not rewritten.
- Monthly estimates spread each price over its billing period with simple constants: 30 days = 1 month, 4 weeks = 1 month, 12 months = 1 year. A monthly subscription uses `price ÷ duration`; a yearly one divides by 12. Yearly projections are the monthly estimate × 12. Estimates are rounded to cents.
- Totals are grouped by currency and are never converted between currencies. The dashboard shows one box per currency in use; the profile shows only the account's currency.

The application has no payment history, so it cannot report what has actually been paid — only the current prices and their estimated ongoing cost.

## Validation and security notes

- Passwords are hashed with Werkzeug and authentication state is stored in Flask's signed session cookie.
- Flask-WTF forms provide CSRF tokens, and all form handlers validate on submit.
- Logout is a POST request protected by a CSRF token, so it cannot be triggered by a cross-site link or image request.
- Login and registration routes have Flask-Limiter rate limits. Rate limiting relies on the client IP; `ProxyFix` is configured to trust one forwarded address, which must match the actual trusted proxy setup when deployed.
- Registration handles a duplicate username race by catching the database's unique-constraint error.
- New subscriptions use the account's profile currency; the form does not offer a currency choice. Editing keeps the subscription's recorded currency.
- Subscription database queries scope records by both subscription ID and owner ID.
- Post-login redirects are restricted to internal paths.
- The app expects `DB_URL` and `SECRET_KEY` to be set in the root `.env` file. Use a strong secret and HTTPS for any deployed instance.

This project has limited test coverage and has not received a production security review. Review deployment configuration before exposing it publicly.

## Deployment notes

- Serve over HTTPS; the session cookie is marked `Secure`.
- Set a strong, private `SECRET_KEY` and a real `DB_URL` in the environment (`.env` is not committed).
- The development server is fine for a demo, but for a hosted preview run the WSGI server already listed in the requirements:

  ```bash
  waitress-serve --listen=0.0.0.0:8000 main:app
  ```

- If TLS is terminated by a reverse proxy, make sure `ProxyFix` is configured for the forwarded scheme so redirects and secure cookies behave correctly. The current configuration trusts one forwarded client address.

## Tests

Run the current test suite from the project root:

```bash
pytest
```

At present, tests cover the next-payment date calculation, monthly amount conversion, and per-currency summary totals. Route, authentication, database, demo-session, profile-currency, and security behavior do not currently have automated test coverage.

## License

No open-source license is currently specified.
