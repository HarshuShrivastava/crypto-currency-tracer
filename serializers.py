"""
Django REST Framework Serializers
Place this in apps/core/serializers.py and apps/api/serializers.py
"""

from rest_framework import serializers
from django.contrib.auth.models import User
from .models import (
    Cryptocurrency, Portfolio, PortfolioHolding, 
    Transaction, PriceAlert, Watchlist, HistoricalPrice, 
    BlockchainWallet, UserPreferences
)


# ============ CORE SERIALIZERS (apps/core/serializers.py) ============

class UserSerializer(serializers.ModelSerializer):
    """Serializer for User model"""
    
    password = serializers.CharField(write_only=True)
    
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'password']
        extra_kwargs = {
            'password': {'write_only': True}
        }
    
    def create(self, validated_data):
        """Create user with encrypted password"""
        password = validated_data.pop('password')
        user = User.objects.create_user(**validated_data)
        user.set_password(password)
        user.save()
        
        # Create user preferences
        UserPreferences.objects.create(user=user)
        
        return user


class CryptocurrencySerializer(serializers.ModelSerializer):
    """Serializer for Cryptocurrency model"""
    
    price_change_24h_formatted = serializers.SerializerMethodField()
    market_cap_formatted = serializers.SerializerMethodField()
    volume_24h_formatted = serializers.SerializerMethodField()
    
    class Meta:
        model = Cryptocurrency
        fields = [
            'id', 'symbol', 'name', 'description', 'current_price',
            'market_cap', 'market_cap_formatted', 'circulating_supply',
            'total_supply', 'max_supply', 'price_change_24h',
            'price_change_24h_formatted', 'price_change_percentage_24h',
            'volume_24h', 'volume_24h_formatted', 'last_updated',
            'is_active', 'coin_gecko_id', 'coin_market_cap_id'
        ]
        read_only_fields = ['id', 'last_updated', 'market_cap', 'volume_24h']
    
    def get_price_change_24h_formatted(self, obj):
        """Format price change as currency"""
        return f"${abs(obj.price_change_24h):.2f}"
    
    def get_market_cap_formatted(self, obj):
        """Format market cap with abbreviations"""
        if obj.market_cap >= 1_000_000_000:
            return f"${obj.market_cap / 1_000_000_000:.2f}B"
        elif obj.market_cap >= 1_000_000:
            return f"${obj.market_cap / 1_000_000:.2f}M"
        else:
            return f"${obj.market_cap:,.2f}"
    
    def get_volume_24h_formatted(self, obj):
        """Format 24h volume with abbreviations"""
        if obj.volume_24h >= 1_000_000_000:
            return f"${obj.volume_24h / 1_000_000_000:.2f}B"
        elif obj.volume_24h >= 1_000_000:
            return f"${obj.volume_24h / 1_000_000:.2f}M"
        else:
            return f"${obj.volume_24h:,.2f}"


class PortfolioHoldingSerializer(serializers.ModelSerializer):
    """Serializer for PortfolioHolding model"""
    
    cryptocurrency_name = serializers.CharField(source='cryptocurrency.name', read_only=True)
    cryptocurrency_symbol = serializers.CharField(source='cryptocurrency.symbol', read_only=True)
    current_price = serializers.DecimalField(source='cryptocurrency.current_price', 
                                            max_digits=20, decimal_places=8, read_only=True)
    current_value = serializers.SerializerMethodField()
    profit_loss = serializers.SerializerMethodField()
    profit_loss_percentage = serializers.SerializerMethodField()
    
    class Meta:
        model = PortfolioHolding
        fields = [
            'id', 'cryptocurrency', 'cryptocurrency_name', 'cryptocurrency_symbol',
            'quantity', 'average_buy_price', 'current_price', 'current_value',
            'profit_loss', 'profit_loss_percentage', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
    
    def get_current_value(self, obj):
        """Calculate current value of holding"""
        return float(obj.calculate_value())
    
    def get_profit_loss(self, obj):
        """Calculate profit/loss for holding"""
        return float(obj.calculate_profit_loss())
    
    def get_profit_loss_percentage(self, obj):
        """Calculate profit/loss percentage"""
        return float(obj.calculate_profit_loss_percentage())


class PortfolioSerializer(serializers.ModelSerializer):
    """Serializer for Portfolio model"""
    
    holdings = PortfolioHoldingSerializer(many=True, read_only=True)
    holdings_count = serializers.SerializerMethodField()
    total_invested = serializers.SerializerMethodField()
    total_current_value = serializers.SerializerMethodField()
    total_profit_loss = serializers.SerializerMethodField()
    total_profit_loss_percentage = serializers.SerializerMethodField()
    
    class Meta:
        model = Portfolio
        fields = [
            'id', 'name', 'description', 'initial_value', 'current_value',
            'total_current_value', 'total_invested', 'total_profit_loss',
            'total_profit_loss_percentage', 'created_at', 'updated_at',
            'is_public', 'holdings', 'holdings_count'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at', 'current_value']
    
    def get_holdings_count(self, obj):
        """Get number of holdings"""
        return obj.holdings.count()
    
    def get_total_invested(self, obj):
        """Calculate total invested amount"""
        total = sum(holding.quantity * holding.average_buy_price 
                   for holding in obj.holdings.all())
        return float(total)
    
    def get_total_current_value(self, obj):
        """Get current portfolio value"""
        return float(obj.calculate_current_value())
    
    def get_total_profit_loss(self, obj):
        """Calculate total profit/loss"""
        invested = self.get_total_invested(obj)
        current = self.get_total_current_value(obj)
        return float(current - invested)
    
    def get_total_profit_loss_percentage(self, obj):
        """Calculate total profit/loss percentage"""
        invested = self.get_total_invested(obj)
        current = self.get_total_current_value(obj)
        return float(((current - invested) / invested * 100) if invested > 0 else 0)


class TransactionSerializer(serializers.ModelSerializer):
    """Serializer for Transaction model"""
    
    cryptocurrency_name = serializers.CharField(source='cryptocurrency.name', read_only=True)
    cryptocurrency_symbol = serializers.CharField(source='cryptocurrency.symbol', read_only=True)
    
    class Meta:
        model = Transaction
        fields = [
            'id', 'portfolio', 'cryptocurrency', 'cryptocurrency_name',
            'cryptocurrency_symbol', 'transaction_type', 'quantity',
            'price_per_unit', 'total_amount', 'fee', 'exchange',
            'transaction_hash', 'notes', 'transaction_date', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def validate(self, data):
        """Validate transaction data"""
        if data['quantity'] <= 0:
            raise serializers.ValidationError("Quantity must be greater than 0")
        
        if data['price_per_unit'] <= 0:
            raise serializers.ValidationError("Price per unit must be greater than 0")
        
        # Calculate and set total amount
        data['total_amount'] = data['quantity'] * data['price_per_unit']
        
        return data


class PriceAlertSerializer(serializers.ModelSerializer):
    """Serializer for PriceAlert model"""
    
    cryptocurrency_name = serializers.CharField(source='cryptocurrency.name', read_only=True)
    cryptocurrency_symbol = serializers.CharField(source='cryptocurrency.symbol', read_only=True)
    
    class Meta:
        model = PriceAlert
        fields = [
            'id', 'cryptocurrency', 'cryptocurrency_name', 'cryptocurrency_symbol',
            'alert_type', 'target_price', 'target_percentage', 'is_active',
            'is_triggered', 'created_at', 'triggered_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'triggered_at']
    
    def validate(self, data):
        """Validate alert data"""
        alert_type = data['alert_type']
        
        if alert_type in ['ABOVE', 'BELOW'] and not data.get('target_price'):
            raise serializers.ValidationError("Target price is required for ABOVE/BELOW alerts")
        
        if alert_type == 'PERCENTAGE_CHANGE' and not data.get('target_percentage'):
            raise serializers.ValidationError("Target percentage is required for PERCENTAGE_CHANGE alerts")
        
        return data


class WatchlistSerializer(serializers.ModelSerializer):
    """Serializer for Watchlist model"""
    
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
        read_only_fields = ['id', 'user', 'added_at']


class HistoricalPriceSerializer(serializers.ModelSerializer):
    """Serializer for HistoricalPrice model"""
    
    cryptocurrency_name = serializers.CharField(source='cryptocurrency.name', read_only=True)
    cryptocurrency_symbol = serializers.CharField(source='cryptocurrency.symbol', read_only=True)
    
    class Meta:
        model = HistoricalPrice
        fields = [
            'id', 'cryptocurrency', 'cryptocurrency_name', 'cryptocurrency_symbol',
            'timestamp', 'open_price', 'high_price', 'low_price', 'close_price',
            'volume', 'market_cap'
        ]
        read_only_fields = ['id']


class BlockchainWalletSerializer(serializers.ModelSerializer):
    """Serializer for BlockchainWallet model"""
    
    wallet_address_short = serializers.SerializerMethodField()
    
    class Meta:
        model = BlockchainWallet
        fields = [
            'id', 'blockchain', 'wallet_address', 'wallet_address_short',
            'label', 'is_active', 'balance', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at', 'balance']
    
    def get_wallet_address_short(self, obj):
        """Get shortened wallet address for display"""
        address = obj.wallet_address
        if len(address) > 10:
            return f"{address[:6]}...{address[-4:]}"
        return address


class UserPreferencesSerializer(serializers.ModelSerializer):
    """Serializer for UserPreferences model"""
    
    class Meta:
        model = UserPreferences
        fields = [
            'id', 'default_currency', 'theme', 'email_alerts',
            'push_notifications', 'auto_refresh', 'refresh_interval',
            'preferred_exchanges', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'user', 'created_at', 'updated_at']


# ============ NESTED SERIALIZERS FOR DETAILED RESPONSES ============

class PortfolioDetailSerializer(PortfolioSerializer):
    """Detailed portfolio serializer with full transaction history"""
    
    transactions = TransactionSerializer(many=True, read_only=True)
    
    class Meta(PortfolioSerializer.Meta):
        fields = PortfolioSerializer.Meta.fields + ['transactions']


class CryptocurrencyDetailSerializer(CryptocurrencySerializer):
    """Detailed cryptocurrency serializer with historical data"""
    
    historical_prices = HistoricalPriceSerializer(many=True, read_only=True)
    price_history_7d = serializers.SerializerMethodField()
    price_history_30d = serializers.SerializerMethodField()
    
    class Meta(CryptocurrencySerializer.Meta):
        fields = CryptocurrencySerializer.Meta.fields + [
            'historical_prices', 'price_history_7d', 'price_history_30d'
        ]
    
    def get_price_history_7d(self, obj):
        """Get 7-day price history"""
        prices = HistoricalPrice.objects.filter(
            cryptocurrency=obj,
            timestamp__gte=timezone.now() - timedelta(days=7)
        ).order_by('timestamp')
        return HistoricalPriceSerializer(prices, many=True).data
    
    def get_price_history_30d(self, obj):
        """Get 30-day price history"""
        prices = HistoricalPrice.objects.filter(
            cryptocurrency=obj,
            timestamp__gte=timezone.now() - timedelta(days=30)
        ).order_by('timestamp')
        return HistoricalPriceSerializer(prices, many=True).data


# ============ VALIDATION SERIALIZERS ============

class PortfolioCreateSerializer(PortfolioSerializer):
    """Serializer for creating portfolios"""
    
    class Meta(PortfolioSerializer.Meta):
        fields = ['name', 'description', 'is_public']


class TransactionCreateSerializer(TransactionSerializer):
    """Serializer for creating transactions"""
    
    class Meta(TransactionSerializer.Meta):
        fields = [
            'cryptocurrency', 'transaction_type', 'quantity',
            'price_per_unit', 'fee', 'exchange', 'transaction_hash',
            'notes', 'transaction_date'
        ]


class WatchlistCreateSerializer(WatchlistSerializer):
    """Serializer for adding to watchlist"""
    
    class Meta:
        model = Watchlist
        fields = ['cryptocurrency', 'notes']


class PriceAlertCreateSerializer(PriceAlertSerializer):
    """Serializer for creating price alerts"""
    
    class Meta(PriceAlertSerializer.Meta):
        fields = [
            'cryptocurrency', 'alert_type', 'target_price',
            'target_percentage'
        ]


# ============ SUMMARY SERIALIZERS ============

class MarketOverviewSerializer(serializers.Serializer):
    """Serializer for market overview data"""
    
    top_cryptocurrencies = CryptocurrencySerializer(many=True)
    market_summary = serializers.DictField()
    total_market_cap = serializers.DecimalField(max_digits=20, decimal_places=2)
    total_volume_24h = serializers.DecimalField(max_digits=20, decimal_places=2)
    gainers = CryptocurrencySerializer(many=True)
    losers = CryptocurrencySerializer(many=True)


class PortfolioPerformanceSerializer(serializers.Serializer):
    """Serializer for portfolio performance data"""
    
    portfolio_id = serializers.UUIDField()
    portfolio_name = serializers.CharField()
    total_invested = serializers.DecimalField(max_digits=20, decimal_places=2)
    total_current_value = serializers.DecimalField(max_digits=20, decimal_places=2)
    total_profit_loss = serializers.DecimalField(max_digits=20, decimal_places=2)
    total_profit_loss_percentage = serializers.DecimalField(max_digits=10, decimal_places=2)
    holdings = PortfolioHoldingSerializer(many=True)