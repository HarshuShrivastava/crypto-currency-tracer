# apps/core/urls.py
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import CryptocurrencyViewSet, PortfolioViewSet, WatchlistViewSet, api_root

router = DefaultRouter()
router.register(r'cryptocurrencies', CryptocurrencyViewSet, basename='cryptocurrency')
router.register(r'portfolios', PortfolioViewSet, basename='portfolio')
router.register(r'watchlist', WatchlistViewSet, basename='watchlist')

urlpatterns = [
    path('api/', include(router.urls)),          # ✅ correctly prefixed here
    path('api/market/', api_root, name='api-root'),
]
