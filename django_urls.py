"""
URL Configurations
Place these in their respective apps/urls.py files
"""

# ============ MAIN PROJECT URLS (crypto_tracker/urls.py) ============

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', TemplateView.as_view(template_name='dashboard.html'), name='dashboard'),
    path('api/', include('apps.api.urls')),
    path('api/auth/', include('apps.api.auth_urls')),
    path('portfolios/', include('apps.core.portfolio_urls')),
    path('watchlist/', include('apps.core.watchlist_urls')),
    path('cryptocurrencies/', include('apps.core.crypto_urls')),
    path('blockchain/', include('apps.blockchain.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)

# WebSocket URL patterns
from django.urls import re_path
from channels.routing import URLRouter
from apps.api.consumers import PriceConsumer

websocket_urlpatterns = [
    re_path(r'ws/prices/$', PriceConsumer.as_asgi()),
]


# ============ API URLS (apps/api/urls.py) ============

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import (
    CryptocurrencyViewSet, PortfolioViewSet, WatchlistViewSet,
    PriceAlertViewSet, market_overview, refresh_prices,
    portfolio_performance, wallet_balance, create_wallet
)

router = DefaultRouter()
router.register(r'cryptocurrencies', CryptocurrencyViewSet)
router.register(r'portfolios', PortfolioViewSet, basename='portfolio')
router.register(r'watchlist', WatchlistViewSet, basename='watchlist')
router.register(r'alerts', PriceAlertViewSet, basename='alert')

urlpatterns = [
    path('', include(router.urls)),
    path('market-overview/', market_overview, name='market-overview'),
    path('refresh-prices/', refresh_prices, name='refresh-prices'),
    path('portfolio/<uuid:portfolio_id>/performance/', portfolio_performance, name='portfolio-performance'),
    path('wallet/balance/', wallet_balance, name='wallet-balance'),
    path('wallet/create/', create_wallet, name='create-wallet'),
]


# ============ CORE APP URLS (apps/core/urls.py) ============

from django.urls import path
from .views import (
    dashboard, portfolio_detail, cryptocurrency_detail,
    portfolio_list, watchlist_view, market_overview_view
)

urlpatterns = [
    path('', dashboard, name='dashboard'),
    path('portfolios/', portfolio_list, name='portfolio-list'),
    path('portfolios/<uuid:portfolio_id>/', portfolio_detail, name='portfolio-detail'),
    path('crypto/<str:symbol>/', cryptocurrency_detail, name='crypto-detail'),
    path('watchlist/', watchlist_view, name='watchlist'),
    path('markets/', market_overview_view, name='market-overview-view'),
]


# ============ BLOCKCHAIN APP URLS (apps/blockchain/urls.py) ============

from django.urls import path
from .views import (
    wallet_list, wallet_detail, create_wallet_view,
    wallet_transactions, send_transaction
)

urlpatterns = [
    path('wallets/', wallet_list, name='wallet-list'),
    path('wallets/<uuid:wallet_id>/', wallet_detail, name='wallet-detail'),
    path('wallets/create/', create_wallet_view, name='create-wallet-view'),
    path('wallets/<uuid:wallet_id>/transactions/', wallet_transactions, name='wallet-transactions'),
    path('wallets/<uuid:wallet_id>/send/', send_transaction, name='send-transaction'),
]