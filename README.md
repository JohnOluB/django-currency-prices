# Live Currency Prices — Django Demo

A small Django web application by **Adebayo John Adeolu** that integrates a live
exchange-rate API and connects the frontend to fetch and display up-to-date
currency prices, with a built-in converter (USD → NGN by default).

## What it shows

- **Python / Django end to end** — views, URL routing, templates, settings
  via environment variables.
- **External API integration** — live rates from the free, keyless
  [ExchangeRate-API](https://www.exchangerate-api.com/docs/free) endpoint,
  wrapped in a service layer (`rates/services.py`) with caching, timeouts and
  graceful error handling.
- **Frontend fetching live data** — the page is server-rendered with featured
  rates (NGN, EUR, GBP, GHS, KES, ZAR, …), and JavaScript refreshes prices and
  runs conversions against Django JSON endpoints (`/api/rates/`, `/api/convert/`).
- **Money-safe maths** — conversions use `Decimal`, including cross-rates
  between two non-USD currencies.
- **Tests** — unit tests for conversion logic and API parsing with mocked HTTP.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python manage.py runserver
# open http://127.0.0.1:8000/
```

## Test it

```bash
python manage.py test
```

## API

- `GET /api/rates/?base=USD` → `{ "base": "USD", "updated": "...", "rates": { ... } }`
- `GET /api/convert/?amount=100&from=USD&to=NGN` → `{ "result": "139526.92", ... }`

## Notes

Rates are cached for one hour (the upstream feed updates roughly daily).
Set `EXCHANGE_RATE_API_URL` to swap in a different provider without code changes.
