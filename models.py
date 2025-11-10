"""
Database Models for Cryptocurrency Tracker
Place this in apps/core/models.py
"""

from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
import uuid


class Cryptocurrency(models.Model):
    """Model for storing cryptocurrency information"""
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    symbol = models.CharField(max_length=10, unique=True, db_index=True)
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    current_price = models.DecimalField(max_digits=20, decimal_places=8, default=0)
    market_cap = models.BigIntegerField(default=0)
    circulating_supply = models.DecimalField(max_digits=30, decimal_places=8, default=0)
    total_supply = models.DecimalField(max_digits=30, decimal_places=8, default=0)
    max_supply = models.DecimalField(max_digits=30, decimal_places=8, null=True, blank=True)
    price_change_24h = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    price_change_percentage_24h = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    volume_24h = models.BigIntegerField(default=0)
    last_updated = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    coin_gecko_id = models.CharField(max_length=50, unique=True, null=True, blank=True)
    coin_market_cap_id = models.IntegerField(null=True, blank=True)
    
    class Meta:
        verbose_name_plural = "Cryptocurrencies"
        ordering = ['name']
    
    def __str__(self):
        return f"{self.name} ({self.symbol.upper()})"


class Portfolio(models.Model):
    """Model for user portfolios"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='portfolios')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, null=True)
    initial_value = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    current_value = models.DecimalField(max_digits=20, decimal_places=2, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_public = models.BooleanField(default=False)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username}'s {self.name}"
    
    def calculate_current_value(self):
        """Calculate current portfolio value"""
        total = 0
        for holding in self.holdings.all():
            total += holding.calculate_value()
        self.current_value = total
        self.save()
        return total


class PortfolioHolding(models.Model):
    """Model for individual holdings in a portfolio"""
    
    portfolio = models.ForeignKey(Portfolio, on_delete=models.CASCADE, related_name='holdings')
    cryptocurrency = models.ForeignKey(Cryptocurrency, on_delete=models.CASCADE)
    quantity = models.DecimalField(max_digits=30, decimal_places=8, validators=[MinValueValidator(0)])
    average_buy_price = models.DecimalField(max_digits=20, decimal_places=8)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['portfolio', 'cryptocurrency']
        ordering = ['-updated_at']
    
    def __str__(self):
        return f"{self.portfolio.name} - {self.cryptocurrency.symbol}: {self.quantity}"
    
    def calculate_value(self):
        """Calculate current value of holding"""
        return self.quantity * self.cryptocurrency.current_price
    
    def calculate_profit_loss(self):
        """Calculate profit/loss for this holding"""
        current_value = self.calculate_value()
        cost_basis = self.quantity * self.average_buy_price
        return current_value - cost_basis
    
    def calculate_profit_loss_percentage(self):
        """Calculate profit/loss percentage"""
        if self.average_buy_price == 0:
            return 0
        current_price = self.cryptocurrency.current_price
        return ((current_price - self.average_buy_price) / self.average_buy_price) * 100


class Transaction(models.Model):
    """Model for tracking transactions"""
    
    TRANSACTION_TYPES = [
        ('BUY', 'Buy'),
        ('SELL', 'Sell'),
        ('TRANSFER_IN', 'Transfer In'),
        ('TRANSFER_OUT', 'Transfer Out'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='transactions')
    portfolio = models.ForeignKey(Portfolio, on_delete=models.CASCADE, related_name='transactions')
    cryptocurrency = models.ForeignKey(Cryptocurrency, on_delete=models.CASCADE)
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPES)
    quantity = models.DecimalField(max_digits=30, decimal_places=8, validators=[MinValueValidator(0)])
    price_per_unit = models.DecimalField(max_digits=20, decimal_places=8)
    total_amount = models.DecimalField(max_digits=20, decimal_places=2)
    fee = models.DecimalField(max_digits=20, decimal_places=8, default=0)
    exchange = models.CharField(max_length=50, blank=True, null=True)
    transaction_hash = models.CharField(max_length=100, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)
    transaction_date = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-transaction_date']
    
    def __str__(self):
        return f"{self.transaction_type} {self.quantity} {self.cryptocurrency.symbol} at ${self.price_per_unit}"


class PriceAlert(models.Model):
    """Model for price alerts"""
    
    ALERT_TYPES = [
        ('ABOVE', 'Price Above'),
        ('BELOW', 'Price Below'),
        ('PERCENTAGE_CHANGE', 'Percentage Change'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='price_alerts')
    cryptocurrency = models.ForeignKey(Cryptocurrency, on_delete=models.CASCADE)
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    target_price = models.DecimalField(max_digits=20, decimal_places=8, null=True, blank=True)
    target_percentage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    is_triggered = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    triggered_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        unique_together = ['user', 'cryptocurrency', 'alert_type', 'target_price', 'target_percentage']
    
    def __str__(self):
        return f"{self.user.username} - {self.cryptocurrency.symbol} {self.alert_type}"


class Watchlist(models.Model):
    """Model for user watchlists"""
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='watchlists')
    cryptocurrency = models.ForeignKey(Cryptocurrency, on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True, null=True)
    
    class Meta:
        unique_together = ['user', 'cryptocurrency']
        ordering = ['-added_at']
    
    def __str__(self):
        return f"{self.user.username} watching {self.cryptocurrency.symbol}"


class HistoricalPrice(models.Model):
    """Model for storing historical price data"""
    
    cryptocurrency = models.ForeignKey(Cryptocurrency, on_delete=models.CASCADE, related_name='historical_prices')
    timestamp = models.DateTimeField(db_index=True)
    open_price = models.DecimalField(max_digits=20, decimal_places=8)
    high_price = models.DecimalField(max_digits=20, decimal_places=8)
    low_price = models.DecimalField(max_digits=20, decimal_places=8)
    close_price = models.DecimalField(max_digits=20, decimal_places=8)
    volume = models.BigIntegerField(default=0)
    market_cap = models.BigIntegerField(default=0)
    
    class Meta:
        unique_together = ['cryptocurrency', 'timestamp']
        ordering = ['-timestamp']
        indexes = [
            models.Index(fields=['cryptocurrency', 'timestamp']),
        ]
    
    def __str__(self):
        return f"{self.cryptocurrency.symbol} - {self.timestamp}: ${self.close_price}"


class BlockchainWallet(models.Model):
    """Model for storing blockchain wallet information"""
    
    BLOCKCHAINS = [
        ('ethereum', 'Ethereum'),
        ('bitcoin', 'Bitcoin'),
        ('binance_smart_chain', 'Binance Smart Chain'),
        ('polygon', 'Polygon'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='blockchain_wallets')
    blockchain = models.CharField(max_length=50, choices=BLOCKCHAINS)
    wallet_address = models.CharField(max_length=100, unique=True)
    private_key_encrypted = models.TextField(blank=True, null=True)  # Encrypted private key
    label = models.CharField(max_length=100)
    is_active = models.BooleanField(default=True)
    balance = models.DecimalField(max_digits=30, decimal_places=8, default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        unique_together = ['user', 'wallet_address']
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.username} - {self.blockchain} wallet ({self.label})"


class UserPreferences(models.Model):
    """Model for storing user preferences"""
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='preferences')
    default_currency = models.CharField(max_length=3, default='USD')
    theme = models.CharField(max_length=20, choices=[('light', 'Light'), ('dark', 'Dark')], default='light')
    email_alerts = models.BooleanField(default=True)
    push_notifications = models.BooleanField(default=False)
    auto_refresh = models.BooleanField(default=True)
    refresh_interval = models.IntegerField(default=60, validators=[MinValueValidator(30), MaxValueValidator(300)])
    preferred_exchanges = models.TextField(blank=True, null=True)  # JSON string of preferred exchanges
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.user.username}'s preferences"