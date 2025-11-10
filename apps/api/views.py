"""
API Views for Cryptocurrency Tracker
"""

from django.db import models
from rest_framework import viewsets, status, serializers
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
import requests

from apps.core.models import Cryptocurrency, Portfolio, Watchlist, PortfolioHolding


# ========================
# 1️⃣ Cryptocurrency ViewSet
# ========================
class CryptocurrencyViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for cryptocurrency data"""
    queryset = Cryptocurrency.objects.filter(is_active=True)
    permission_classes = [IsAuthenticated]

    def get_serializer_class(self):
        class CryptocurrencySerializer(serializers.ModelSerializer):
            class Meta:
                model = Cryptocurrency
                fields = '__all__'
        return CryptocurrencySerializer

    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search cryptocurrencies"""
        query = request.query_params.get('q', '')
        if not query:
            return Response({'error': 'Search query required'}, status=status.HTTP_400_BAD_REQUEST)

        cryptos = self.queryset.filter(
            models.Q(symbol__icontains=query) |
            models.Q(name__icontains=query)
        )[:10]

        serializer = self.get_serializer(cryptos, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['get'])
    def current_price(self, request, pk=None):
        """Get current price for a cryptocurrency"""
        crypto = self.get_object()
        return Response({
            'symbol': crypto.symbol,
            'name': crypto.name,
            'current_price': crypto.current_price,
            'price_change_24h': crypto.price_change_24h,
            'price_change_percentage_24h': crypto.price_change_percentage_24h,
            'market_cap': crypto.market_cap,
            'volume_24h': crypto.volume_24h,
            'last_updated': crypto.last_updated,
        })


# ========================
# 2️⃣ Portfolio ViewSet
# ========================
class PortfolioViewSet(viewsets.ModelViewSet):
    """API endpoint for portfolio management"""
    
    
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Portfolio.objects.filter(user=self.request.user).prefetch_related('holdings__cryptocurrency')

    def get_serializer_class(self):
        class PortfolioSerializer(serializers.ModelSerializer):
            total_value = serializers.SerializerMethodField()
            total_invested = serializers.SerializerMethodField()
            total_profit_loss = serializers.SerializerMethodField()
            holdings_count = serializers.SerializerMethodField()

            class Meta:
                model = Portfolio
                fields = [
                    'id', 'name', 'description', 'initial_value', 'current_value',
                    'total_value', 'total_invested', 'total_profit_loss',
                    'holdings_count', 'created_at', 'updated_at', 'is_public'
                ]
                read_only_fields = ['user', 'current_value', 'total_value']

            def get_total_value(self, obj):
                return float(obj.calculate_current_value())

            def get_total_invested(self, obj):
                total = sum(h.quantity * h.average_buy_price for h in obj.holdings.all())
                return float(total)

            def get_total_profit_loss(self, obj):
                return float(self.get_total_value(obj) - self.get_total_invested(obj))

            def get_holdings_count(self, obj):
                return obj.holdings.count()

        return PortfolioSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(detail=True, methods=['post'])
    def add_holding(self, request, pk=None):
        """Add a holding to portfolio"""
        portfolio = self.get_object()
        crypto_id = request.data.get('cryptocurrency')
        quantity = request.data.get('quantity')
        buy_price = request.data.get('buy_price')

        if not all([crypto_id, quantity, buy_price]):
            return Response({'error': 'cryptocurrency, quantity, and buy_price are required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            crypto = Cryptocurrency.objects.get(id=crypto_id)
            holding, created = PortfolioHolding.objects.update_or_create(
                portfolio=portfolio,
                cryptocurrency=crypto,
                defaults={
                    'quantity': quantity,
                    'average_buy_price': buy_price
                }
            )

            portfolio.calculate_current_value()
            return Response({'status': 'holding added', 'created': created})
        except Cryptocurrency.DoesNotExist:
            return Response({'error': 'Invalid cryptocurrency ID'}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=True, methods=['get'])
    def performance(self, request, pk=None):
        """Get portfolio performance analytics"""
        portfolio = self.get_object()
        holdings = portfolio.holdings.select_related('cryptocurrency').all()

        performance_data = []
        total_invested = total_current = 0

        for h in holdings:
            current_value = h.calculate_value()
            invested_value = h.quantity * h.average_buy_price
            profit_loss = current_value - invested_value
            profit_loss_percentage = h.calculate_profit_loss_percentage()

            total_invested += invested_value
            total_current += current_value

            performance_data.append({
                'cryptocurrency': h.cryptocurrency.symbol,
                'quantity': float(h.quantity),
                'average_buy_price': float(h.average_buy_price),
                'current_price': float(h.cryptocurrency.current_price),
                'current_value': float(current_value),
                'invested_value': float(invested_value),
                'profit_loss': float(profit_loss),
                'profit_loss_percentage': float(profit_loss_percentage)
            })

        total_profit_loss = total_current - total_invested
        total_profit_loss_percentage = (total_profit_loss / total_invested * 100) if total_invested > 0 else 0

        return Response({
            'portfolio_id': portfolio.id,
            'portfolio_name': portfolio.name,
            'total_invested': float(total_invested),
            'total_current_value': float(total_current),
            'total_profit_loss': float(total_profit_loss),
            'total_profit_loss_percentage': float(total_profit_loss_percentage),
            'holdings': performance_data
        })


# ========================
# 3️⃣ Watchlist ViewSet
# ========================
class WatchlistViewSet(viewsets.ModelViewSet):
    """API endpoint for watchlist management"""
    
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return Watchlist.objects.filter(user=self.request.user).select_related('cryptocurrency')

    def get_serializer_class(self):
        class WatchlistSerializer(serializers.ModelSerializer):
            cryptocurrency_name = serializers.CharField(source='cryptocurrency.name', read_only=True)
            cryptocurrency_symbol = serializers.CharField(source='cryptocurrency.symbol', read_only=True)
            current_price = serializers.DecimalField(source='cryptocurrency.current_price',
                                                     max_digits=20, decimal_places=8, read_only=True)
            price_change_24h = serializers.DecimalField(source='cryptocurrency.price_change_24h',
                                                        max_digits=10, decimal_places=2, read_only=True)

            class Meta:
                model = Watchlist
                fields = [
                    'id', 'cryptocurrency', 'cryptocurrency_name', 'cryptocurrency_symbol',
                    'current_price', 'price_change_24h', 'added_at', 'notes'
                ]
                read_only_fields = ['user', 'added_at']

        return WatchlistSerializer

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


# ========================
# 4️⃣ Market Overview via CoinGecko (Live API)
# ========================
@api_view(['GET'])
def api_root(request):
    """
    Fetch live cryptocurrency data from CoinGecko API and return it as JSON.
    """
    
    try:
        response = requests.get(
            "https://api.coingecko.com/api/v3/coins/markets",
            params={
                "vs_currency": "usd",
                "ids": "bitcoin,ethereum,dogecoin,solana,cardano",
                "order": "market_cap_desc",
                "per_page": 5,
                "page": 1,
                "sparkline": "false",
            },
            timeout=10
        )
        response.raise_for_status()
        data = response.json()

        crypto_data = [{
            "name": coin["name"],
            "symbol": coin["symbol"].upper(),
            "current_price_usd": coin["current_price"],
            "market_cap_usd": coin["market_cap"],
            "price_change_24h": coin["price_change_percentage_24h"],
            "logo": coin["image"],
        } for coin in data]

        return Response({
            "status": "success",
            "data_source": "CoinGecko API",
            "cryptocurrencies": crypto_data
        })

    except requests.exceptions.RequestException as e:
        return Response({
            "status": "error",
            "message": f"API request failed: {e}"
        }, status=status.HTTP_502_BAD_GATEWAY)
    except Exception as e:
        return Response({
            "status": "error",
            "message": str(e)
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
