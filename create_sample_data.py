#!/usr/bin/env python3
"""
Create sample cryptocurrency data
"""

import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'crypto_tracker.settings')
django.setup()

from apps.core.models import Cryptocurrency
from decimal import Decimal

def create_sample_cryptocurrencies():
    """Create sample cryptocurrency data"""
    cryptocurrencies = [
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
        }
    ]
    
    created_count = 0
    for crypto_data in cryptocurrencies:
        crypto, created = Cryptocurrency.objects.get_or_create(
            symbol=crypto_data['symbol'],
            defaults=crypto_data
        )
        if created:
            print(f"Created {crypto.name}")
            created_count += 1
        else:
            print(f"{crypto.name} already exists")
    
    print(f"\nTotal cryptocurrencies created: {created_count}")
    print(f"Total cryptocurrencies in database: {Cryptocurrency.objects.count()}")

if __name__ == '__main__':
    create_sample_cryptocurrencies()