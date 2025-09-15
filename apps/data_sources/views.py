import requests
from django.http import JsonResponse

def crypto_data_view(request):
    """
    Fetches cryptocurrency data from the CoinGecko API and returns it as JSON.
    """
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": 10,
        "page": 1,
        "sparkline": "false"
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()  # Raise an exception for bad status codes
        data = response.json()
        return JsonResponse(data, safe=False)
    except requests.exceptions.RequestException as e:
        # Handle connection errors, timeouts, etc.
        return JsonResponse({"error": f"Error fetching data from CoinGecko: {e}"}, status=500)
    except Exception as e:
        # Handle other potential errors
        return JsonResponse({"error": f"An unexpected error occurred: {e}"}, status=500)

def stock_data_view(request):
    """
    Fetches stock data from the Alpha Vantage API and returns it as JSON.
    NOTE: This view uses a demo API key that only works for the IBM symbol.
          To use other symbols, you need to get a free API key from Alpha Vantage.
    """
    url = "https://www.alphavantage.co/query"
    params = {
        "function": "TIME_SERIES_DAILY_ADJUSTED",
        "symbol": "IBM",
        "apikey": "demo"  # Replace with your own API key for other stocks
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        # The API returns a note about the demo key, which we can check for.
        if "Note" in data:
            return JsonResponse({"error": "Demo API key limit reached or invalid symbol."}, status=400)

        # The actual time series data is in the "Time Series (Daily)" key.
        time_series = data.get("Time Series (Daily)", {})

        # Format the data for the chart. We'll take the last 30 days.
        chart_data = []
        for date, values in list(time_series.items())[:30]:
            chart_data.append({
                "date": date,
                "close": values["4. close"]
            })

        return JsonResponse(chart_data, safe=False)
    except requests.exceptions.RequestException as e:
        return JsonResponse({"error": f"Error fetching data from Alpha Vantage: {e}"}, status=500)
    except Exception as e:
        return JsonResponse({"error": f"An unexpected error occurred: {e}"}, status=500)

def market_movers_view(request):
    """
    Fetches top gainers, losers, and most actively traded stocks from Alpha Vantage.
    NOTE: This view uses a demo API key.
    """
    url = "https://www.alphavantage.co/query"
    params = {
        "function": "TOP_GAINERS_LOSERS",
        "apikey": "demo"
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        if "Note" in data:
            return JsonResponse({"error": "Demo API key limit reached."}, status=400)

        return JsonResponse(data, safe=False)
    except requests.exceptions.RequestException as e:
        return JsonResponse({"error": f"Error fetching data from Alpha Vantage: {e}"}, status=500)
    except Exception as e:
        return JsonResponse({"error": f"An unexpected error occurred: {e}"}, status=500)
