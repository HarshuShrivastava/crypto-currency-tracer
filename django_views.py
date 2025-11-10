"""
Django Views and API Endpoints
Place this in apps/core/views.py and apps/api/views.py
"""

from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.views import View
from rest_framework import viewsets, status, permissions
from rest_framework.decorators import action, api_view, permission_classes
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django.db.models import Sum, Q, F
from django.utils import timezone
from datetime import timedelta
import json

from .models import (
    Cryptocurrency, Portfolio, PortfolioHolding, 
    Transaction, PriceAlert, Watchlist, HistoricalPrice
)
from .services import CryptoPriceService, PriceAlertService
from apps.blockchain.services import EthereumService, TokenService


# ============ WEB VIEWS (apps/core/views.py) ============

@login_required
def dashboard(request):
    """Main dashboard view"""
    user = request.user
    portfolios = Portfolio.objects.filter(user=user).prefetch_related('holdings__cryptocurrency')
    watchlist = Watchlist.objects.filter(user=user).select_related('cryptocurrency')
    
    # Calculate total portfolio value
    total_value = sum(portfolio.calculate_current_value() for portfolio in portfolios)
    
    # Get top cryptocurrencies
    price_service = CryptoPriceService()
    top_cryptos = price_service.get_top_cryptocurrencies(10)
    
    context = {
        'portfolios': portfolios,
        'watchlist': watchlist,
        'total_value': total_value,
        'top_cryptos': top_cryptos,
    }
    
    return render(request, 'dashboard.html', context)


@login_required
def portfolio_detail(request, portfolio_id):
    """Portfolio detail view"""
    portfolio = get_object_or_404(Portfolio, id=portfolio_id, user=request.user)
    holdings = portfolio.holdings.select_related('cryptocurrency').all()
    transactions = portfolio.transactions.select_related('cryptocurrency').order_by('-transaction_date')[:20]
    
    context = {
        'portfolio': portfolio,
        'holdings': holdings,
        'transactions': transactions,
    }
    
    return render(request, 'portfolio_detail.html', context)


@login_required
def cryptocurrency_detail(request, symbol):
    """Cryptocurrency detail view"""
    crypto = get_object_or_404(Cryptocurrency, symbol=symbol.upper())
    
    # Get historical data
    price_service = CryptoPriceService()
    historical_data = price_service.get_historical_prices(symbol, days=30)
    current_price = price_service.get_current_price(symbol)
    
    # Check if in watchlist
    in_watchlist = Watchlist.objects.filter(user=request.user, cryptocurrency=crypto).exists()
    
    context = {
        'cryptocurrency': crypto,
        'historical_data': historical_data,
        'current_price': current_price,
        'in_watchlist': in_watchlist,
    }
    
    return render(request, 'crypto_detail.html', context)


# ============ API VIEWSETS (apps/api/views.py) ============

class StandardResultsSetPagination(PageNumberPagination):
    """Custom pagination class"""
    page_size = 20
    page_size_query_param = 'page_size'
    max_page_size = 100


class CryptocurrencyViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for cryptocurrency data"""
    queryset = Cryptocurrency.objects.filter(is_active=True)
    serializer_class = 'CryptocurrencySerializer'  # Define in serializers.py
    pagination_class = StandardResultsSetPagination
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def search(self, request):
        """Search cryptocurrencies"""
        query = request.query_params.get('q', '')
        if not query:
            return Response({'error': 'Search query required'}, status=status.HTTP_400_BAD_REQUEST)
        
        price_service = CryptoPriceService()
        results = price_service.search_cryptocurrencies(query)
        
        return Response(results)
    
    @action(detail=True, methods=['get'])
    def price_history(self, request, pk=None):
        """Get price history for a cryptocurrency"""
        crypto = self.get_object()
        days = int(request.query_params.get('days', 7))
        
        price_service = CryptoPriceService()
        historical_data = price_service.get_historical_prices(crypto.symbol, days)
        
        if historical_data:
            return Response(historical_data)
        return Response({'error': 'Unable to fetch historical data'}, 
                       status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=True, methods=['get'])
    def current_price(self, request, pk=None):
        """Get current price for a cryptocurrency"""
        crypto = self.get_object()
        
        price_service = CryptoPriceService()
        price_data = price_service.get_current_price(crypto.symbol)
        
        if price_data:
            return Response(price_data)
        return Response({'error': 'Unable to fetch price data'}, 
                       status=status.HTTP_404_NOT_FOUND)


class PortfolioViewSet(viewsets.ModelViewSet):
    """API endpoint for portfolio management"""
    serializer_class = 'PortfolioSerializer'  # Define in serializers.py
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Portfolio.objects.filter(user=self.request.user).prefetch_related('holdings')
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)
    
    @action(detail=True, methods=['post'])
    def add_holding(self, request, pk=None):
        """Add a holding to portfolio"""
        portfolio = self.get_object()
        crypto_id = request.data.get('cryptocurrency')
        quantity = request.data.get('quantity')
        buy_price = request.data.get('buy_price')
        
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
        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['post'])
    def add_transaction(self, request, pk=None):
        """Add a transaction to portfolio"""
        portfolio = self.get_object()
        
        serializer = 'TransactionSerializer'(data=request.data)  # Define in serializers.py
        if serializer.is_valid():
            transaction = serializer.save(portfolio=portfolio, user=request.user)
            
            # Update holdings
            self._update_holdings_from_transaction(transaction)
            portfolio.calculate_current_value()
            
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    def _update_holdings_from_transaction(self, transaction):
        """Update portfolio holdings based on transaction"""
        crypto = transaction.cryptocurrency
        portfolio = transaction.portfolio
        
        if transaction.transaction_type in ['BUY', 'TRANSFER_IN']:
            holding, created = PortfolioHolding.objects.get_or_create(
                portfolio=portfolio,
                cryptocurrency=crypto,
                defaults={'quantity': 0, 'average_buy_price': 0}
            )
            
            if holding.quantity == 0:
                holding.average_buy_price = transaction.price_per_unit
            else:
                total_cost = (holding.quantity * holding.average_buy_price + 
                            transaction.quantity * transaction.price_per_unit)
                total_quantity = holding.quantity + transaction.quantity
                holding.average_buy_price = total_cost / total_quantity
            
            holding.quantity += transaction.quantity
            holding.save()
            
        elif transaction.transaction_type in ['SELL', 'TRANSFER_OUT']:
            holding = PortfolioHolding.objects.filter(
                portfolio=portfolio,
                cryptocurrency=crypto
            ).first()
            
            if holding:
                holding.quantity -= transaction.quantity
                if holding.quantity <= 0:
                    holding.delete()
                else:
                    holding.save()


class WatchlistViewSet(viewsets.ModelViewSet):
    """API endpoint for watchlist management"""
    serializer_class = 'WatchlistSerializer'  # Define in serializers.py
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return Watchlist.objects.filter(user=self.request.user).select_related('cryptocurrency')
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class PriceAlertViewSet(viewsets.ModelViewSet):
    """API endpoint for price alerts"""
    serializer_class = 'PriceAlertSerializer'  # Define in serializers.py
    permission_classes = [permissions.IsAuthenticated]
    
    def get_queryset(self):
        return PriceAlert.objects.filter(user=self.request.user).select_related('cryptocurrency')
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


# ============ BLOCKCHAIN API VIEWS ============

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def wallet_balance(request):
    """Get wallet balance"""
    address = request.query_params.get('address')
    blockchain = request.query_params.get('blockchain', 'ethereum')
    
    if not address:
        return Response({'error': 'Wallet address required'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    try:
        if blockchain == 'ethereum':
            eth_service = EthereumService()
            balance = eth_service.get_balance(address)
            
            if balance is not None:
                return Response({
                    'address': address,
                    'balance': balance,
                    'blockchain': 'ethereum'
                })
        
        return Response({'error': 'Unable to fetch balance'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def create_wallet(request):
    """Create a new blockchain wallet"""
    blockchain = request.data.get('blockchain', 'ethereum')
    
    try:
        if blockchain == 'ethereum':
            eth_service = EthereumService()
            wallet = eth_service.create_wallet()
            
            if wallet:
                # Save wallet to database (encrypt private key)
                from apps.blockchain.services import WalletSecurityService
                security_service = WalletSecurityService()
                
                from apps.core.models import BlockchainWallet
                encrypted_key = security_service.encrypt_private_key(wallet['private_key'])
                
                db_wallet = BlockchainWallet.objects.create(
                    user=request.user,
                    blockchain=blockchain,
                    wallet_address=wallet['address'],
                    private_key_encrypted=encrypted_key,
                    label=f"{blockchain.title()} Wallet"
                )
                
                return Response({
                    'id': str(db_wallet.id),
                    'address': wallet['address'],
                    'blockchain': blockchain,
                    'label': db_wallet.label
                })
        
        return Response({'error': 'Unsupported blockchain'}, 
                       status=status.HTTP_400_BAD_REQUEST)
    
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# ============ UTILITY API VIEWS ============

@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def market_overview(request):
    """Get market overview data"""
    try:
        price_service = CryptoPriceService()
        
        # Get top 20 cryptocurrencies
        top_cryptos = price_service.get_top_cryptocurrencies(20)
        
        # Get market summary
        total_market_cap = sum(crypto['market_cap'] for crypto in top_cryptos if crypto['market_cap'])
        total_volume = sum(crypto['total_volume'] for crypto in top_cryptos if crypto['total_volume'])
        
        # Calculate market trends (simplified)
        gainers = [crypto for crypto in top_cryptos if crypto.get('price_change_percentage_24h', 0) > 0][:5]
        losers = [crypto for crypto in top_cryptos if crypto.get('price_change_percentage_24h', 0) < 0][:5]
        
        return Response({
            'top_cryptocurrencies': top_cryptos,
            'market_summary': {
                'total_market_cap': total_market_cap,
                'total_volume_24h': total_volume,
                'gainers': gainers,
                'losers': losers
            }
        })
    
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST'])
@permission_classes([permissions.IsAuthenticated])
def refresh_prices(request):
    """Manually refresh cryptocurrency prices"""
    try:
        price_service = CryptoPriceService()
        
        # Get all active cryptocurrencies
        cryptos = Cryptocurrency.objects.filter(is_active=True)
        updated_count = 0
        
        for crypto in cryptos:
            price_data = price_service.get_current_price(crypto.symbol)
            if price_data:
                crypto.current_price = price_data['price']
                crypto.market_cap = price_data.get('market_cap', 0)
                crypto.price_change_24h = price_data.get('change_24h', 0)
                crypto.price_change_percentage_24h = price_data.get('price_change_percentage_24h', 0)
                crypto.volume_24h = price_data.get('volume_24h', 0)
                crypto.save()
                updated_count += 1
        
        return Response({
            'status': 'success',
            'updated_count': updated_count,
            'total_count': cryptos.count()
        })
    
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
@permission_classes([permissions.IsAuthenticated])
def portfolio_performance(request, portfolio_id):
    """Get portfolio performance analytics"""
    try:
        portfolio = get_object_or_404(Portfolio, id=portfolio_id, user=request.user)
        holdings = portfolio.holdings.select_related('cryptocurrency').all()
        
        performance_data = []
        total_invested = 0
        total_current = 0
        
        for holding in holdings:
            current_value = holding.calculate_value()
            invested_value = holding.quantity * holding.average_buy_price
            profit_loss = current_value - invested_value
            profit_loss_percentage = holding.calculate_profit_loss_percentage()
            
            total_invested += invested_value
            total_current += current_value
            
            performance_data.append({
                'cryptocurrency': holding.cryptocurrency.symbol,
                'quantity': float(holding.quantity),
                'average_buy_price': float(holding.average_buy_price),
                'current_price': float(holding.cryptocurrency.current_price),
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
    
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)