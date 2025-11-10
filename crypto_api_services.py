"""
Cryptocurrency API Services
Place this in apps/core/services.py
"""

import requests
import json
import time
from datetime import datetime, timedelta
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone
import logging

logger = logging.getLogger(__name__)


class CoinGeckoService:
    """Service for fetching data from CoinGecko API"""
    
    BASE_URL = "https://api.coingecko.com/api/v3"
    
    def __init__(self):
        self.api_key = getattr(settings, 'COINGECKO_API_KEY', None)
        self.session = requests.Session()
        if self.api_key:
            self.session.headers.update({'X-CG-Pro-API-Key': self.api_key})
    
    def get_coin_list(self):
        """Get list of all supported coins"""
        try:
            cache_key = 'coingecko_coin_list'
            cached_data = cache.get(cache_key)
            
            if cached_data:
                return cached_data
            
            url = f"{self.BASE_URL}/coins/list"
            response = self.session.get(url)
            response.raise_for_status()
            
            data = response.json()
            cache.set(cache_key, data, timeout=3600)  # Cache for 1 hour
            return data
            
        except Exception as e:
            logger.error(f"Error fetching coin list from CoinGecko: {e}")
            return []
    
    def get_coin_price(self, coin_id, vs_currencies='usd'):
        """Get current price for a specific coin"""
        try:
            cache_key = f'coingecko_price_{coin_id}_{vs_currencies}'
            cached_data = cache.get(cache_key)
            
            if cached_data:
                return cached_data
            
            url = f"{self.BASE_URL}/simple/price"
            params = {
                'ids': coin_id,
                'vs_currencies': vs_currencies,
                'include_24hr_change': 'true',
                'include_24hr_vol': 'true',
                'include_market_cap': 'true',
                'include_last_updated_at': 'true'
            }
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            cache.set(cache_key, data, timeout=60)  # Cache for 1 minute
            return data
            
        except Exception as e:
            logger.error(f"Error fetching price for {coin_id}: {e}")
            return None
    
    def get_coin_market_data(self, coin_id, vs_currency='usd', days=7):
        """Get market chart data for a coin"""
        try:
            cache_key = f'coingecko_market_{coin_id}_{vs_currency}_{days}'
            cached_data = cache.get(cache_key)
            
            if cached_data:
                return cached_data
            
            url = f"{self.BASE_URL}/coins/{coin_id}/market_chart"
            params = {
                'vs_currency': vs_currency,
                'days': days,
                'interval': 'hourly' if days <= 1 else 'daily'
            }
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            cache.set(cache_key, data, timeout=300)  # Cache for 5 minutes
            return data
            
        except Exception as e:
            logger.error(f"Error fetching market data for {coin_id}: {e}")
            return None
    
    def get_top_cryptocurrencies(self, vs_currency='usd', limit=100):
        """Get top cryptocurrencies by market cap"""
        try:
            cache_key = f'coingecko_top_{vs_currency}_{limit}'
            cached_data = cache.get(cache_key)
            
            if cached_data:
                return cached_data
            
            url = f"{self.BASE_URL}/coins/markets"
            params = {
                'vs_currency': vs_currency,
                'order': 'market_cap_desc',
                'per_page': limit,
                'page': 1,
                'sparkline': 'false'
            }
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            cache.set(cache_key, data, timeout=120)  # Cache for 2 minutes
            return data
            
        except Exception as e:
            logger.error(f"Error fetching top cryptocurrencies: {e}")
            return []


class CoinMarketCapService:
    """Service for fetching data from CoinMarketCap API"""
    
    BASE_URL = "https://pro-api.coinmarketcap.com/v1"
    
    def __init__(self):
        self.api_key = getattr(settings, 'COINMARKETCAP_API_KEY', None)
        self.session = requests.Session()
        if self.api_key:
            self.session.headers.update({'X-CMC_PRO_API_KEY': self.api_key})
    
    def get_cryptocurrency_listings(self, limit=100, sort='market_cap'):
        """Get cryptocurrency listings"""
        try:
            cache_key = f'cmc_listings_{limit}_{sort}'
            cached_data = cache.get(cache_key)
            
            if cached_data:
                return cached_data
            
            url = f"{self.BASE_URL}/cryptocurrency/listings/latest"
            params = {
                'start': '1',
                'limit': str(limit),
                'sort': sort,
                'cryptocurrency_type': 'all',
                'tag': 'all'
            }
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            data = response.json()
            cache.set(cache_key, data, timeout=120)  # Cache for 2 minutes
            return data
            
        except Exception as e:
            logger.error(f"Error fetching listings from CoinMarketCap: {e}")
            return None


class BinanceService:
    """Service for Binance API integration"""
    
    BASE_URL = "https://api.binance.com"
    
    def __init__(self):
        self.api_key = getattr(settings, 'BINANCE_API_KEY', None)
        self.secret_key = getattr(settings, 'BINANCE_SECRET_KEY', None)
        self.session = requests.Session()
        if self.api_key:
            self.session.headers.update({'X-MBX-APIKEY': self.api_key})
    
    def get_ticker_price(self, symbol='BTCUSDT'):
        """Get ticker price for a symbol"""
        try:
            url = f"{self.BASE_URL}/api/v3/ticker/price"
            params = {'symbol': symbol}
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            logger.error(f"Error fetching ticker price for {symbol}: {e}")
            return None
    
    def get_24hr_ticker(self, symbol='BTCUSDT'):
        """Get 24hr ticker statistics"""
        try:
            url = f"{self.BASE_URL}/api/v3/ticker/24hr"
            params = {'symbol': symbol}
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            logger.error(f"Error fetching 24hr ticker for {symbol}: {e}")
            return None
    
    def get_order_book(self, symbol='BTCUSDT', limit=100):
        """Get order book depth"""
        try:
            url = f"{self.BASE_URL}/api/v3/depth"
            params = {'symbol': symbol, 'limit': limit}
            
            response = self.session.get(url, params=params)
            response.raise_for_status()
            
            return response.json()
            
        except Exception as e:
            logger.error(f"Error fetching order book for {symbol}: {e}")
            return None


class CryptoPriceService:
    """Main service for cryptocurrency price data"""
    
    def __init__(self):
        self.coingecko = CoinGeckoService()
        self.coinmarketcap = CoinMarketCapService()
        self.binance = BinanceService()
    
    def get_current_price(self, symbol, vs_currency='usd'):
        """Get current price for a cryptocurrency"""
        # Try CoinGecko first
        coin_list = self.coingecko.get_coin_list()
        coin_id = None
        
        for coin in coin_list:
            if coin['symbol'].upper() == symbol.upper():
                coin_id = coin['id']
                break
        
        if coin_id:
            price_data = self.coingecko.get_coin_price(coin_id, vs_currency)
            if price_data and coin_id in price_data:
                return {
                    'symbol': symbol.upper(),
                    'price': price_data[coin_id][vs_currency],
                    'change_24h': price_data[coin_id].get(f'{vs_currency}_24h_change', 0),
                    'market_cap': price_data[coin_id].get(f'{vs_currency}_market_cap', 0),
                    'volume_24h': price_data[coin_id].get(f'{vs_currency}_24h_vol', 0),
                    'source': 'coingecko',
                    'last_updated': price_data[coin_id].get('last_updated_at')
                }
        
        # Fallback to Binance for popular pairs
        binance_symbol = f"{symbol.upper()}{'USDT' if symbol.upper() != 'USDT' else 'BUSD'}"
        ticker = self.binance.get_ticker_price(binance_symbol)
        if ticker:
            return {
                'symbol': symbol.upper(),
                'price': float(ticker['price']),
                'change_24h': 0,  # Need separate call for 24hr data
                'market_cap': 0,
                'volume_24h': 0,
                'source': 'binance',
                'last_updated': int(time.time())
            }
        
        return None
    
    def get_historical_prices(self, symbol, days=7, vs_currency='usd'):
        """Get historical price data"""
        coin_list = self.coingecko.get_coin_list()
        coin_id = None
        
        for coin in coin_list:
            if coin['symbol'].upper() == symbol.upper():
                coin_id = coin['id']
                break
        
        if coin_id:
            market_data = self.coingecko.get_coin_market_data(coin_id, vs_currency, days)
            if market_data and 'prices' in market_data:
                return {
                    'symbol': symbol.upper(),
                    'prices': market_data['prices'],
                    'market_caps': market_data.get('market_caps', []),
                    'volumes': market_data.get('total_volumes', []),
                    'vs_currency': vs_currency,
                    'days': days
                }
        
        return None
    
    def get_top_cryptocurrencies(self, limit=50):
        """Get top cryptocurrencies"""
        data = self.coingecko.get_top_cryptocurrencies(limit=limit)
        if data:
            return [
                {
                    'symbol': coin['symbol'].upper(),
                    'name': coin['name'],
                    'current_price': coin['current_price'],
                    'market_cap': coin['market_cap'],
                    'market_cap_rank': coin['market_cap_rank'],
                    'price_change_24h': coin.get('price_change_24h', 0),
                    'price_change_percentage_24h': coin.get('price_change_percentage_24h', 0),
                    'total_volume': coin.get('total_volume', 0),
                    'circulating_supply': coin.get('circulating_supply', 0),
                    'last_updated': coin.get('last_updated')
                }
                for coin in data
            ]
        return []
    
    def search_cryptocurrencies(self, query):
        """Search for cryptocurrencies"""
        coin_list = self.coingecko.get_coin_list()
        results = []
        
        query_lower = query.lower()
        for coin in coin_list:
            if (query_lower in coin['id'].lower() or 
                query_lower in coin['name'].lower() or 
                query_lower in coin['symbol'].lower()):
                results.append({
                    'id': coin['id'],
                    'name': coin['name'],
                    'symbol': coin['symbol'].upper()
                })
        
        return results[:20]  # Limit to 20 results


class PriceAlertService:
    """Service for managing price alerts"""
    
    def __init__(self):
        self.price_service = CryptoPriceService()
    
    def check_alerts(self):
        """Check all active price alerts"""
        from apps.core.models import PriceAlert, Cryptocurrency
        
        active_alerts = PriceAlert.objects.filter(is_active=True, is_triggered=False)
        
        for alert in active_alerts:
            try:
                current_price = self.price_service.get_current_price(alert.cryptocurrency.symbol)
                if not current_price:
                    continue
                
                price = float(current_price['price'])
                should_trigger = False
                
                if alert.alert_type == 'ABOVE' and alert.target_price:
                    should_trigger = price >= float(alert.target_price)
                elif alert.alert_type == 'BELOW' and alert.target_price:
                    should_trigger = price <= float(alert.target_price)
                elif alert.alert_type == 'PERCENTAGE_CHANGE' and alert.target_percentage:
                    change_24h = float(current_price['change_24h'])
                    should_trigger = abs(change_24h) >= float(alert.target_percentage)
                
                if should_trigger:
                    self.trigger_alert(alert, current_price)
                    
            except Exception as e:
                logger.error(f"Error checking alert {alert.id}: {e}")
    
    def trigger_alert(self, alert, price_data):
        """Trigger a price alert"""
        try:
            alert.is_triggered = True
            alert.triggered_at = timezone.now()
            alert.save()
            
            # Here you would send notification (email, push, etc.)
            # For now, just log it
            logger.info(f"Alert triggered for {alert.user.username}: {alert.cryptocurrency.symbol} {alert.alert_type}")
            
            # TODO: Send email/push notification
            # self.send_notification(alert, price_data)
            
        except Exception as e:
            logger.error(f"Error triggering alert {alert.id}: {e}")