from django.urls import path
from . import views

urlpatterns = [
    path("api/crypto/", views.crypto_data_view, name="crypto_data"),
    path("api/stocks/", views.stock_data_view, name="stock_data"),
    path("api/market-movers/", views.market_movers_view, name="market_movers"),
]
