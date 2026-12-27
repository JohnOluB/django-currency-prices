"""Live currency-price fetching and conversion logic.

Kept separate from the views so it can be unit-tested without HTTP,
and so the external API can be swapped by changing one setting.
"""
from decimal import Decimal, InvalidOperation

import requests
from django.conf import settings
from django.core.cache import cache

# Currencies shown on the homepage, in display order.
FEATURED = ["NGN", "EUR", "GBP", "GHS", "KES", "ZAR", "CAD", "AUD", "JPY", "CNY"]
CACHE_SECONDS = 60 * 60  # upstream updates roughly daily; cache for an hour


class RateUnavailable(Exception):
    """Raised when live rates cannot be fetched or parsed."""


def fetch_rates(base="USD"):
    """Return (rates dict, last-updated string) for `base`, cached."""
    base = base.upper()
    cache_key = f"rates:{base}"
    cached = cache.get(cache_key)
    if cached:
        return cached
    url = settings.EXCHANGE_RATE_API_URL.format(base=base)
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        payload = response.json()
    except (requests.RequestException, ValueError) as exc:
        raise RateUnavailable(str(exc)) from exc
    if payload.get("result") != "success" or "rates" not in payload:
        raise RateUnavailable("Unexpected response from exchange-rate API")
    result = (payload["rates"], payload.get("time_last_update_utc", ""))
    cache.set(cache_key, result, CACHE_SECONDS)
    return result


def convert(amount, from_currency, to_currency, rates):
    """Convert `amount` between two currencies using USD-based `rates`."""
    try:
        amount = Decimal(str(amount))
        from_rate = Decimal(str(rates[from_currency.upper()]))
        to_rate = Decimal(str(rates[to_currency.upper()]))
    except (KeyError, InvalidOperation) as exc:
        raise RateUnavailable("Unknown currency or invalid amount") from exc
    if from_rate == 0:
        raise RateUnavailable("Invalid exchange rate")
    return (amount / from_rate * to_rate).quantize(Decimal("0.01"))
