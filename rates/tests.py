from decimal import Decimal
from unittest.mock import patch

from django.test import SimpleTestCase

from .services import RateUnavailable, convert, fetch_rates

SAMPLE = {"USD": 1, "NGN": 1400.0, "EUR": 0.9, "GBP": 0.8}


class ConvertTests(SimpleTestCase):
    def test_usd_to_ngn(self):
        self.assertEqual(convert(10, "USD", "NGN", SAMPLE), Decimal("14000.00"))

    def test_cross_rate_eur_to_gbp(self):
        # 90 EUR = 100 USD = 80 GBP
        self.assertEqual(convert(90, "EUR", "GBP", SAMPLE), Decimal("80.00"))

    def test_unknown_currency_raises(self):
        with self.assertRaises(RateUnavailable):
            convert(1, "USD", "XXX", SAMPLE)


class FetchRatesTests(SimpleTestCase):
    @patch("rates.services.requests.get")
    def test_fetch_parses_payload(self, mock_get):
        mock_get.return_value.json.return_value = {
            "result": "success",
            "rates": SAMPLE,
            "time_last_update_utc": "Sun, 27 Dec 2026 00:02:31 +0000",
        }
        mock_get.return_value.raise_for_status.return_value = None
        rates, updated = fetch_rates("USD")
        self.assertEqual(rates["NGN"], 1400.0)
        self.assertIn("27 Dec 2026", updated)
