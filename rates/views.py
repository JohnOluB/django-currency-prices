from django.http import JsonResponse
from django.shortcuts import render

from .services import FEATURED, RateUnavailable, convert, fetch_rates


def index(request):
    """Homepage: live featured rates, server-rendered."""
    context = {"base": "USD", "rows": [], "updated": "", "error": None}
    try:
        rates, updated = fetch_rates("USD")
        context["rows"] = [
            {"code": code, "rate": rates[code]} for code in FEATURED if code in rates
        ]
        context["updated"] = updated
        context["currencies"] = sorted(rates.keys())
    except RateUnavailable:
        context["error"] = "Live rates are unavailable right now. Please try again shortly."
        context["currencies"] = FEATURED
    return render(request, "rates/index.html", context)


def api_rates(request):
    """JSON endpoint the frontend fetches for fresh prices."""
    base = request.GET.get("base", "USD")
    try:
        rates, updated = fetch_rates(base)
    except RateUnavailable as exc:
        return JsonResponse({"error": str(exc)}, status=502)
    return JsonResponse({"base": base.upper(), "updated": updated, "rates": rates})


def api_convert(request):
    """JSON conversion endpoint: ?amount=100&from=USD&to=NGN"""
    try:
        rates, updated = fetch_rates("USD")
        result = convert(
            request.GET.get("amount", "1"),
            request.GET.get("from", "USD"),
            request.GET.get("to", "NGN"),
            rates,
        )
    except RateUnavailable as exc:
        return JsonResponse({"error": str(exc)}, status=400)
    return JsonResponse({
        "amount": request.GET.get("amount", "1"),
        "from": request.GET.get("from", "USD").upper(),
        "to": request.GET.get("to", "NGN").upper(),
        "result": str(result),
        "updated": updated,
    })
