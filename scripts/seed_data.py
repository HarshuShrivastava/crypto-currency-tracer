#!/usr/bin/env python3
"""
Seed Data Script for Cryptocurrency Tracker
This script populates the database with initial data
"""

import os
import sys
import django
from decimal import Decimal
from datetime import datetime, timedelta
import random

# Add project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'crypto_tracker.settings')
django.setup()

from django.contrib.auth.models import User
from django.utils import timezone
from apps.core.models import (
    Cryptocurrency, Portfolio, PortfolioHolding, 
    Transaction, Watchlist, HistoricalPrice, UserPreferences
)


def create_sample_users():
    """Create sample users for testing"""
    print("Creating sample users...")
    
    users_data = [
        {
            'username': 'john_crypto',
            'email': 'john@example.com',
            'first_name': 'John',
            'last_name': 'Doe',
            'password': 'testpass123'
        },
        {
            'username': 'jane_trader',
            'email': 'jane@example.com',
            'first_name': 'Jane',
            'last_name': 'Smith',
            'password': 'testpass123'
        },
        {
            'username': 'bob_investor',
            'email': 'bob@example.com',
            'first_name': 'Bob',
            'last_name': 'Johnson',
            'password': 'testpass123'
        }
    ]
    
    created_users = []
    for user_data in users_data:
        user, created = User.objects.get_or_create(
            username=user_data['username'],
            defaults={
                'email': user_data['email'],
                'first_name': user_data['first_name'],
                'last_name': user_data['last_name'],
            }
        )
        
        if created:
            user.set_password(user_data['password'])
            user.save()
            print(f"Created user: {user.username}")
            created_users.append(user)
        else:
            print(f"User already exists: {user.username}")
            created_users.append(user)
    
    return created_users


def create_cryptocurrencies():
    """Create sample cryptocurrency data"""
    print("Creating cryptocurrencies...")
    
    cryptocurrencies_data = [
        {
            'symbol': 'BTC',
            'name': 'Bitcoin',
            'description': 'The first and most well-known cryptocurrency',
            'current_price': Decimal('43250.50'),
            'market_cap': 845000000000,
            'circulating_supply': Decimal('19500000'),
            'total_supply': Decimal('21000000'),
            'price_change_24h': Decimal('250.50'),
            'price_change_percentage_24h': Decimal('0.58'),
            'volume_24h': 12500000000,
            'coin_gecko_id': 'bitcoin'
        },
        {
            'symbol': 'ETH',
            'name': 'Ethereum',
            'description': 'A decentralized platform for smart contracts',
            'current_price': Decimal('2280.25'),
            'market_cap': 274000000000,
            'circulating_supply': Decimal('120200000'),
            'total_supply': Decimal('120200000'),
            'price_change_24h': Decimal('45.30'),
            'price_change_percentage_24h': Decimal('2.03'),
            'volume_24h': 8900000000,
            'coin_gecko_id': 'ethereum'
        },
        {
            'symbol': 'BNB',
            'name': 'Binance Coin',
            'description': 'Cryptocurrency used on the Binance exchange',
            'current_price': Decimal('315.80'),
            'market_cap': 48500000000,
            'circulating_supply': Decimal('153800000'),
            'total_supply': Decimal('153800000'),
            'price_change_24h': Decimal('5.20'),
            'price_change_percentage_24h': Decimal('1.67'),
            'volume_24h': 1200000000,
            'coin_gecko_id': 'binancecoin'
        },
        {
            'symbol': 'SOL',
            'name': 'Solana',
            'description': 'High-performance blockchain supporting builders',
            'current_price': Decimal('98.45'),
            'market_cap': 42500000000,
            'circulating_supply': Decimal('432000000'),
            'total_supply': Decimal('576000000'),
            'price_change_24h': Decimal('-2.15'),
            'price_change_percentage_24h': Decimal('-2.14'),
            'volume_24h': 2100000000,
            'coin_gecko_id': 'solana'
        },
        {
            'symbol': 'XRP',
            'name': 'Ripple',
            'description': 'Digital payment protocol and cryptocurrency',
            'current_price': Decimal('0.6150'),
            'market_cap': 33500000000,
            'circulating_supply': Decimal('54400000000'),
            'total_supply': Decimal('100000000000'),
            'price_change_24h': Decimal('0.0085'),
            'price_change_percentage_24h': Decimal('1.40'),
            'volume_24h': 1100000000,
            'coin_gecko_id': 'ripple'
        },
        {
            'symbol': 'ADA',
            'name': 'Cardano',
            'description': 'Proof-of-stake blockchain platform',
            'current_price': Decimal('0.5825'),
            'market_cap': 20500000000,
            'circulating_supply': Decimal('35200000000'),
            'total_supply': Decimal('45000000000'),
            'price_change_24h': Decimal('-0.0125'),
            'price_change_percentage_24h': Decimal('-2.10'),
            'volume_24h': 450000000,
            'coin_gecko_id': 'cardano'
        },
        {
            'symbol': 'DOT',
            'name': 'Polkadot',
            'description': 'Multi-chain interchange protocol',
            'current_price': Decimal('7.85'),
            'market_cap': 10500000000,
            'circulating_supply': Decimal('1340000000'),
            'total_supply': Decimal('1380000000'),
            'price_change_24h': Decimal('0.25'),
            'price_change_percentage_24h': Decimal('3.29'),
            'volume_24h': 280000000,
            'coin_gecko_id': 'polkadot'
        },
        {
            'symbol': 'MATIC',
            'name': 'Polygon',
            'description': 'Ethereum scaling platform',
            'current_price': Decimal('0.9250'),
            'market_cap': 8600000000,
            'circulating_supply': Decimal('9300000000'),
            'total_supply': Decimal('10000000000'),
            'price_change_24h': Decimal('0.0350'),
            'price_change_percentage_24h': Decimal('3.93'),
            'volume_24h': 380000000,
            'coin_gecko_id': 'polygon'
        },
        {
            'symbol': 'LINK',
            'name': 'Chainlink',
            'description': 'Decentralized oracle network',
            'current_price': Decimal('14.25'),
            'market_cap': 8400000000,
            'circulating_supply': Decimal('589000000'),
            'total_supply': Decimal('1000000000'),
            'price_change_24h': Decimal('0.45'),
            'price_change_percentage_24h': Decimal('3.26'),
            'volume_24h': 420000000,
            'coin_gecko_id': 'chainlink'
        },
        {
            'symbol': 'AVAX',
            'name': 'Avalanche',
            'description': 'Open-source platform for launching decentralized applications',
            'current_price': Decimal('37.50'),
            'market_cap': 14000000000,
            'circulating_supply': Decimal('373000000'),
            'total_supply': Decimal('395000000'),
            'price_change_24h': Decimal('1.25'),
            'price_change_percentage_24h': Decimal('3.45'),
            'volume_24h': 520000000,
            'coin_gecko_id': 'avalanche-2'
        }
    ]
    
    created_cryptos = []
    for crypto_data in cryptocurrencies_data:
        crypto, created = Cryptocurrency.objects.get_or_create(
            symbol=crypto_data['symbol'],
            defaults=crypto_data
        )
        
        if created:
            print(f"Created cryptocurrency: {crypto.symbol}")
            created_cryptos.append(crypto)
        else:
            print(f"Cryptocurrency already exists: {crypto.symbol}")
            # Update current price
            crypto.current_price = crypto_data['current_price']
            crypto.market_cap = crypto_data['market_cap']
            crypto.price_change_24h = crypto_data['price_change_24h']
            crypto.price_change_percentage_24h = crypto_data['price_change_percentage_24h']
            crypto.volume_24h = crypto_data['volume_24h']
            crypto.save()
            created_cryptos.append(crypto)
    
    return created_cryptos


def create_sample_portfolios(users, cryptocurrencies):
    """Create sample portfolios for users"""
    print("Creating sample portfolios...")
    
    # John's diversified portfolio
    john = users[0]
    john_portfolio = Portfolio.objects.create(
        user=john,
        name="Long-term Holdings",
        description="Diversified portfolio for long-term growth",
        initial_value=Decimal('10000.00')
    )
    
    # Add holdings to John's portfolio
    john_holdings = [
        {'crypto': 'BTC', 'quantity': Decimal('0.15'), 'buy_price': Decimal('40000.00')},
        {'crypto': 'ETH', 'quantity': Decimal('2.5'), 'buy_price': Decimal('2000.00')},
        {'crypto': 'SOL', 'quantity': Decimal('20'), 'buy_price': Decimal('80.00')},
        {'crypto': 'ADA', 'quantity': Decimal('5000'), 'buy_price': Decimal('0.45')},
    ]
    
    for holding_data in john_holdings:
        crypto = next(c for c in cryptocurrencies if c.symbol == holding_data['crypto'])
        PortfolioHolding.objects.create(
            portfolio=john_portfolio,
            cryptocurrency=crypto,
            quantity=holding_data['quantity'],
            average_buy_price=holding_data['buy_price']
        )
    
    # Add transactions for John
    base_date = timezone.now() - timedelta(days=180)
    for i, holding_data in enumerate(john_holdings):
        crypto = next(c for c in cryptocurrencies if c.symbol == holding_data['crypto'])
        Transaction.objects.create(
            user=john,
            portfolio=john_portfolio,
            cryptocurrency=crypto,
            transaction_type='BUY',
            quantity=holding_data['quantity'],
            price_per_unit=holding_data['buy_price'],
            total_amount=holding_data['quantity'] * holding_data['buy_price'],
            exchange='Binance',
            transaction_date=base_date + timedelta(days=i*30)
        )
    
    # Jane's trading portfolio
    jane = users[1]
    jane_portfolio = Portfolio.objects.create(
        user=jane,
        name="Active Trading",
        description="Short to medium term trading positions",
        initial_value=Decimal('5000.00')
    )
    
    jane_holdings = [
        {'crypto': 'ETH', 'quantity': Decimal('1.0'), 'buy_price': Decimal('2200.00')},
        {'crypto': 'BNB', 'quantity': Decimal('8'), 'buy_price': Decimal('300.00')},
        {'crypto': 'MATIC', 'quantity': Decimal('3000'), 'buy_price': Decimal('0.85')},
    ]
    
    for holding_data in jane_holdings:
        crypto = next(c for c in cryptocurrencies if c.symbol == holding_data['crypto'])
        PortfolioHolding.objects.create(
            portfolio=jane_portfolio,
            cryptocurrency=crypto,
            quantity=holding_data['quantity'],
            average_buy_price=holding_data['buy_price']
        )
    
    # Bob's conservative portfolio
    bob = users[2]
    bob_portfolio = Portfolio.objects.create(
        user=bob,
        name="Conservative Portfolio",
        description="Low-risk cryptocurrency investments",
        initial_value=Decimal('15000.00')
    )
    
    bob_holdings = [
        {'crypto': 'BTC', 'quantity': Decimal('0.25'), 'buy_price': Decimal('42000.00')},
        {'crypto': 'ETH', 'quantity': Decimal('3.0'), 'buy_price': Decimal('2100.00')},
    ]
    
    for holding_data in bob_holdings:
        crypto = next(c for c in cryptocurrencies if c.symbol == holding_data['crypto'])
        PortfolioHolding.objects.create(
            portfolio=bob_portfolio,
            cryptocurrency=crypto,
            quantity=holding_data['quantity'],
            average_buy_price=holding_data['buy_price']
        )
    
    print(f"Created portfolios for {len(users)} users")
    return [john_portfolio, jane_portfolio, bob_portfolio]


def create_sample_watchlists(users, cryptocurrencies):
    """Create sample watchlists"""
    print("Creating sample watchlists...")
    
    # John watches emerging projects
    john = users[0]
    watchlist_cryptos = ['SOL', 'AVAX', 'DOT', 'MATIC']
    
    for symbol in watchlist_cryptos:
        crypto = next(c for c in cryptocurrencies if c.symbol == symbol)
        Watchlist.objects.create(
            user=john,
            cryptocurrency=crypto,
            notes=f"Monitoring {symbol} for entry point"
        )
    
    # Jane watches high-volume coins
    jane = users[1]
    watchlist_cryptos = ['XRP', 'LINK', 'ADA']
    
    for symbol in watchlist_cryptos:
        crypto = next(c for c in cryptocurrencies if c.symbol == symbol)
        Watchlist.objects.create(
            user=jane,
            cryptocurrency=crypto,
            notes=f"High volume trading opportunities in {symbol}"
        )
    
    print(f"Created watchlists for {len(users)} users")


def create_historical_prices(cryptocurrencies):
    """Create sample historical price data"""
    print("Creating historical price data...")
    
    # Generate 30 days of historical data
    end_date = timezone.now()
    start_date = end_date - timedelta(days=30)
    
    for crypto in cryptocurrencies[:5]:  # Create data for top 5 cryptos
        current_price = float(crypto.current_price)
        
        for i in range(30):
            date = start_date + timedelta(days=i)
            
            # Generate realistic price fluctuations
            random_factor = random.uniform(0.95, 1.05)
            price = Decimal(str(current_price * random_factor))
            
            # Daily OHLC data
            open_price = price * Decimal(str(random.uniform(0.98, 1.02)))
            close_price = price
            high_price = max(open_price, close_price) * Decimal(str(random.uniform(1.0, 1.05)))
            low_price = min(open_price, close_price) * Decimal(str(random.uniform(0.95, 1.0)))
            volume = random.randint(100000000, 10000000000)
            
            HistoricalPrice.objects.create(
                cryptocurrency=crypto,
                timestamp=date,
                open_price=open_price,
                high_price=high_price,
                low_price=low_price,
                close_price=close_price,
                volume=volume,
                market_cap=crypto.market_cap
            )
    
    print("Created 30 days of historical data for top 5 cryptocurrencies")


def create_user_preferences(users):
    """Create user preferences"""
    print("Creating user preferences...")
    
    for user in users:
        preferences, created = UserPreferences.objects.get_or_create(
            user=user,
            defaults={
                'default_currency': 'USD',
                'theme': random.choice(['light', 'dark']),
                'email_alerts': True,
                'push_notifications': False,
                'auto_refresh': True,
                'refresh_interval': random.choice([30, 60, 120])
            }
        )
        
        if created:
            print(f"Created preferences for {user.username}")
        else:
            print(f"Preferences already exist for {user.username}")


def update_portfolio_values(portfolios):
    """Update portfolio current values"""
    print("Updating portfolio values...")
    
    for portfolio in portfolios:
        current_value = portfolio.calculate_current_value()
        print(f"Portfolio '{portfolio.name}' current value: ${current_value}")


def main():
    """Main seeding function"""
    print("🚀 Starting database seeding...")
    print("=" * 50)
    
    try:
        # Create sample data
        users = create_sample_users()
        cryptocurrencies = create_cryptocurrencies()
        portfolios = create_sample_portfolios(users, cryptocurrencies)
        create_sample_watchlists(users, cryptocurrencies)
        create_historical_prices(cryptocurrencies)
        create_user_preferences(users)
        update_portfolio_values(portfolios)
        
        print("\n✅ Database seeding completed successfully!")
        print("=" * 50)
        print(f"Created {len(users)} users")
        print(f"Created {len(cryptocurrencies)} cryptocurrencies")
        print(f"Created {len(portfolios)} portfolios")
        print("Created historical price data")
        print("Created user preferences")
        
        print("\n🎯 You can now log in with:")
        for user in users:
            print(f"  Username: {user.username} | Password: testpass123")
        
    except Exception as e:
        print(f"\n❌ Error during seeding: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()