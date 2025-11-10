"""
Admin configuration for Cryptocurrency Tracker
"""

from django.contrib import admin
from .models import (
    Cryptocurrency, Portfolio, PortfolioHolding, 
    Transaction, Watchlist, HistoricalPrice, 
    BlockchainWallet, UserPreferences
)


@admin.register(Cryptocurrency)
class CryptocurrencyAdmin(admin.ModelAdmin):
    list_display = ['symbol', 'name', 'current_price', 'market_cap', 'price_change_percentage_24h', 'is_active']
    list_filter = ['is_active', 'last_updated']
    search_fields = ['symbol', 'name']
    ordering = ['name']
    readonly_fields = ['last_updated']


@admin.register(Portfolio)
class PortfolioAdmin(admin.ModelAdmin):
    list_display = ['name', 'user', 'current_value', 'created_at', 'is_public']
    list_filter = ['is_public', 'created_at']
    search_fields = ['name', 'user__username']
    ordering = ['-created_at']
    readonly_fields = ['current_value']
    
    def current_value(self, obj):
        return f"${obj.calculate_current_value():.2f}"


@admin.register(PortfolioHolding)
class PortfolioHoldingAdmin(admin.ModelAdmin):
    list_display = ['portfolio', 'cryptocurrency', 'quantity', 'average_buy_price', 'current_value']
    list_filter = ['portfolio', 'cryptocurrency']
    search_fields = ['portfolio__name', 'cryptocurrency__symbol', 'cryptocurrency__name']
    ordering = ['-updated_at']
    readonly_fields = ['current_value', 'profit_loss', 'profit_loss_percentage']
    
    def current_value(self, obj):
        return f"${obj.calculate_value():.2f}"
    
    def profit_loss(self, obj):
        return f"${obj.calculate_profit_loss():.2f}"
    
    def profit_loss_percentage(self, obj):
        return f"{obj.calculate_profit_loss_percentage():.2f}%"


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ['portfolio', 'cryptocurrency', 'transaction_type', 'quantity', 'price_per_unit', 'total_amount', 'transaction_date']
    list_filter = ['transaction_type', 'transaction_date', 'exchange']
    search_fields = ['portfolio__name', 'cryptocurrency__symbol', 'cryptocurrency__name']
    ordering = ['-transaction_date']
    date_hierarchy = 'transaction_date'


@admin.register(Watchlist)
class WatchlistAdmin(admin.ModelAdmin):
    list_display = ['user', 'cryptocurrency', 'added_at']
    list_filter = ['added_at', 'cryptocurrency']
    search_fields = ['user__username', 'cryptocurrency__symbol', 'cryptocurrency__name']
    ordering = ['-added_at']


@admin.register(HistoricalPrice)
class HistoricalPriceAdmin(admin.ModelAdmin):
    list_display = ['cryptocurrency', 'timestamp', 'close_price', 'volume']
    list_filter = ['timestamp', 'cryptocurrency']
    search_fields = ['cryptocurrency__symbol', 'cryptocurrency__name']
    ordering = ['-timestamp']
    date_hierarchy = 'timestamp'


@admin.register(BlockchainWallet)
class BlockchainWalletAdmin(admin.ModelAdmin):
    list_display = ['user', 'blockchain', 'label', 'wallet_address_short', 'balance', 'is_active']
    list_filter = ['blockchain', 'is_active', 'created_at']
    search_fields = ['user__username', 'label', 'wallet_address']
    ordering = ['-created_at']
    readonly_fields = ['balance']
    
    def wallet_address_short(self, obj):
        address = obj.wallet_address
        if len(address) > 10:
            return f"{address[:6]}...{address[-4:]}"
        return address


@admin.register(UserPreferences)
class UserPreferencesAdmin(admin.ModelAdmin):
    list_display = ['user', 'default_currency', 'theme', 'email_alerts', 'auto_refresh']
    list_filter = ['theme', 'email_alerts', 'push_notifications', 'auto_refresh']
    search_fields = ['user__username']
    ordering = ['user__username']
