"""
Celery Tasks for Cryptocurrency Tracker
Place this in apps/core/tasks.py
"""

import logging
import requests
from datetime import datetime, timedelta
from celery import shared_task
from django.conf import settings
from django.core.cache import cache
from django.utils import timezone
from django.db.models import Sum, Q
from .models import Cryptocurrency, Portfolio, PortfolioHolding, HistoricalPrice, PriceAlert
from .services import CryptoPriceService, PriceAlertService

logger = logging.getLogger(__name__)


@shared_task(bind=True, base='crypto_tracker.celery.BaseTaskWithRetry')
def update_cryptocurrency_prices(self):
    """Update prices for all active cryptocurrencies"""
    try:
        price_service = CryptoPriceService()
        updated_count = 0
        failed_count = 0
        
        # Get all active cryptocurrencies
        cryptos = Cryptocurrency.objects.filter(is_active=True)
        
        for crypto in cryptos:
            try:
                price_data = price_service.get_current_price(crypto.symbol)
                if price_data:
                    # Update cryptocurrency data
                    crypto.current_price = price_data['price']
                    crypto.market_cap = price_data.get('market_cap', 0)
                    crypto.price_change_24h = price_data.get('change_24h', 0)
                    crypto.price_change_percentage_24h = price_data.get('price_change_percentage_24h', 0)
                    crypto.volume_24h = price_data.get('volume_24h', 0)
                    crypto.last_updated = timezone.now()
                    crypto.save()
                    updated_count += 1
                    
                    # Cache current price
                    cache.set(f'price_{crypto.symbol}', price_data, timeout=300)
                else:
                    failed_count += 1
                    logger.warning(f"Failed to fetch price for {crypto.symbol}")
                    
            except Exception as e:
                failed_count += 1
                logger.error(f"Error updating {crypto.symbol}: {e}")
        
        logger.info(f"Price update completed: {updated_count} updated, {failed_count} failed")
        return {
            'updated': updated_count,
            'failed': failed_count,
            'total': cryptos.count()
        }
        
    except Exception as e:
        logger.error(f"Price update task failed: {e}")
        raise self.retry(exc=e)


@shared_task(bind=True, base='crypto_tracker.celery.BaseTaskWithRetry')
def check_price_alerts(self):
    """Check and trigger price alerts"""
    try:
        alert_service = PriceAlertService()
        alert_service.check_alerts()
        
        triggered_alerts = PriceAlert.objects.filter(
            is_triggered=True,
            triggered_at__gte=timezone.now() - timedelta(minutes=5)
        ).count()
        
        logger.info(f"Alert check completed: {triggered_alerts} alerts triggered")
        return {'triggered_alerts': triggered_alerts}
        
    except Exception as e:
        logger.error(f"Alert check task failed: {e}")
        raise self.retry(exc=e)


@shared_task(bind=True, base='crypto_tracker.celery.BaseTaskWithRetry')
def collect_historical_data(self):
    """Collect historical price data for all cryptocurrencies"""
    try:
        price_service = CryptoPriceService()
        collected_count = 0
        failed_count = 0
        
        # Get top 50 cryptocurrencies for historical data
        cryptos = Cryptocurrency.objects.filter(is_active=True)[:50]
        
        for crypto in cryptos:
            try:
                # Get 24-hour historical data
                historical_data = price_service.get_historical_prices(crypto.symbol, days=1)
                
                if historical_data and 'prices' in historical_data:
                    for price_point in historical_data['prices']:
                        timestamp = datetime.fromtimestamp(price_point[0] / 1000, tz=timezone.utc)
                        price = price_point[1]
                        
                        # Create or update historical price record
                        HistoricalPrice.objects.update_or_create(
                            cryptocurrency=crypto,
                            timestamp=timestamp,
                            defaults={
                                'close_price': price,
                                'open_price': price,  # Simplified for now
                                'high_price': price,
                                'low_price': price,
                                'volume': historical_data.get('volumes', [[0, 0]])[0][1]
                            }
                        )
                    
                    collected_count += 1
                else:
                    failed_count += 1
                    
            except Exception as e:
                failed_count += 1
                logger.error(f"Error collecting historical data for {crypto.symbol}: {e}")
        
        logger.info(f"Historical data collection completed: {collected_count} collected, {failed_count} failed")
        return {
            'collected': collected_count,
            'failed': failed_count
        }
        
    except Exception as e:
        logger.error(f"Historical data collection task failed: {e}")
        raise self.retry(exc=e)


@shared_task(bind=True, base='crypto_tracker.celery.BaseTaskWithRetry')
def update_portfolio_values(self):
    """Update current values for all portfolios"""
    try:
        portfolios = Portfolio.objects.all()
        updated_count = 0
        
        for portfolio in portfolios:
            try:
                current_value = portfolio.calculate_current_value()
                updated_count += 1
                
                # Cache portfolio value
                cache.set(f'portfolio_value_{portfolio.id}', current_value, timeout=300)
                
            except Exception as e:
                logger.error(f"Error updating portfolio {portfolio.id}: {e}")
        
        logger.info(f"Portfolio value update completed: {updated_count} portfolios updated")
        return {'updated_portfolios': updated_count}
        
    except Exception as e:
        logger.error(f"Portfolio value update task failed: {e}")
        raise self.retry(exc=e)


@shared_task(bind=True, base='crypto_tracker.celery.BaseTaskWithRetry')
def cleanup_old_data(self):
    """Clean up old historical data to save storage"""
    try:
        # Delete historical data older than 90 days
        cutoff_date = timezone.now() - timedelta(days=90)
        deleted_count = HistoricalPrice.objects.filter(timestamp__lt=cutoff_date).delete()[0]
        
        logger.info(f"Data cleanup completed: {deleted_count} historical records deleted")
        return {'deleted_records': deleted_count}
        
    except Exception as e:
        logger.error(f"Data cleanup task failed: {e}")
        raise self.retry(exc=e)


@shared_task(bind=True, base='crypto_tracker.celery.BaseTaskWithRetry')
def send_daily_portfolio_summary(self):
    """Send daily portfolio summary emails to users"""
    try:
        from django.contrib.auth.models import User
        from django.core.mail import send_mail
        from django.template.loader import render_to_string
        
        users = User.objects.filter(is_active=True)
        sent_count = 0
        
        for user in users:
            try:
                # Get user's portfolios
                portfolios = Portfolio.objects.filter(user=user)
                if not portfolios.exists():
                    continue
                
                total_value = sum(portfolio.calculate_current_value() for portfolio in portfolios)
                
                # Check if user wants email alerts
                if hasattr(user, 'preferences') and user.preferences.email_alerts:
                    # Send email
                    subject = f"Daily Portfolio Summary - ${total_value:,.2f}"
                    message = render_to_string('emails/daily_summary.html', {
                        'user': user,
                        'portfolios': portfolios,
                        'total_value': total_value,
                    })
                    
                    send_mail(
                        subject,
                        message,
                        settings.DEFAULT_FROM_EMAIL,
                        [user.email],
                        html_message=message,
                        fail_silently=False,
                    )
                    sent_count += 1
                
            except Exception as e:
                logger.error(f"Error sending daily summary to {user.username}: {e}")
        
        logger.info(f"Daily summary completed: {sent_count} emails sent")
        return {'sent_emails': sent_count}
        
    except Exception as e:
        logger.error(f"Daily summary task failed: {e}")
        raise self.retry(exc=e)


@shared_task(bind=True)
def refresh_single_cryptocurrency(self, crypto_id):
    """Refresh price for a single cryptocurrency"""
    try:
        crypto = Cryptocurrency.objects.get(id=crypto_id)
        price_service = CryptoPriceService()
        
        price_data = price_service.get_current_price(crypto.symbol)
        if price_data:
            crypto.current_price = price_data['price']
            crypto.market_cap = price_data.get('market_cap', 0)
            crypto.price_change_24h = price_data.get('change_24h', 0)
            crypto.price_change_percentage_24h = price_data.get('price_change_percentage_24h', 0)
            crypto.volume_24h = price_data.get('volume_24h', 0)
            crypto.save()
            
            # Update cache
            cache.set(f'price_{crypto.symbol}', price_data, timeout=300)
            
            return {'success': True, 'symbol': crypto.symbol}
        else:
            return {'success': False, 'error': 'No price data available'}
            
    except Cryptocurrency.DoesNotExist:
        return {'success': False, 'error': 'Cryptocurrency not found'}
    except Exception as e:
        logger.error(f"Error refreshing cryptocurrency {crypto_id}: {e}")
        return {'success': False, 'error': str(e)}


@shared_task(bind=True)
def rebalance_portfolio(self, portfolio_id, target_allocations):
    """
    Rebalance portfolio based on target allocations
    target_allocations: dict of {crypto_id: target_percentage}
    """
    try:
        portfolio = Portfolio.objects.get(id=portfolio_id)
        current_value = portfolio.calculate_current_value()
        
        # Calculate target values for each cryptocurrency
        rebalancing_actions = []
        
        for crypto_id, target_percentage in target_allocations.items():
            crypto = Cryptocurrency.objects.get(id=crypto_id)
            target_value = current_value * (target_percentage / 100)
            
            try:
                holding = PortfolioHolding.objects.get(portfolio=portfolio, cryptocurrency=crypto)
                current_holding_value = holding.calculate_value()
                
                if current_holding_value < target_value:
                    # Need to buy more
                    needed_value = target_value - current_holding_value
                    needed_quantity = needed_value / crypto.current_price
                    rebalancing_actions.append({
                        'action': 'BUY',
                        'cryptocurrency': crypto.symbol,
                        'quantity': needed_quantity,
                        'value': needed_value
                    })
                elif current_holding_value > target_value:
                    # Need to sell
                    excess_value = current_holding_value - target_value
                    excess_quantity = excess_value / crypto.current_price
                    rebalancing_actions.append({
                        'action': 'SELL',
                        'cryptocurrency': crypto.symbol,
                        'quantity': excess_quantity,
                        'value': excess_value
                    })
                    
            except PortfolioHolding.DoesNotExist:
                # New cryptocurrency in portfolio
                needed_quantity = target_value / crypto.current_price
                rebalancing_actions.append({
                    'action': 'BUY',
                    'cryptocurrency': crypto.symbol,
                    'quantity': needed_quantity,
                    'value': target_value
                })
        
        logger.info(f"Portfolio rebalancing calculated for {portfolio.name}: {len(rebalancing_actions)} actions")
        return {
            'portfolio_id': portfolio_id,
            'current_value': current_value,
            'actions': rebalancing_actions
        }
        
    except Exception as e:
        logger.error(f"Error rebalancing portfolio {portfolio_id}: {e}")
        raise self.retry(exc=e)


@shared_task(bind=True)
def generate_portfolio_report(self, portfolio_id, report_type='daily'):
    """Generate portfolio performance report"""
    try:
        portfolio = Portfolio.objects.get(id=portfolio_id)
        
        if report_type == 'daily':
            start_date = timezone.now() - timedelta(days=1)
        elif report_type == 'weekly':
            start_date = timezone.now() - timedelta(weeks=1)
        elif report_type == 'monthly':
            start_date = timezone.now() - timedelta(days=30)
        else:
            start_date = timezone.now() - timedelta(days=1)
        
        # Get transactions in the period
        transactions = portfolio.transactions.filter(
            transaction_date__gte=start_date
        ).order_by('transaction_date')
        
        # Calculate performance metrics
        current_value = portfolio.calculate_current_value()
        holdings = portfolio.holdings.select_related('cryptocurrency').all()
        
        performance_data = []
        for holding in holdings:
            performance_data.append({
                'symbol': holding.cryptocurrency.symbol,
                'quantity': float(holding.quantity),
                'current_value': float(holding.calculate_value()),
                'profit_loss': float(holding.calculate_profit_loss()),
                'profit_loss_percentage': float(holding.calculate_profit_loss_percentage())
            })
        
        report_data = {
            'portfolio_id': portfolio_id,
            'portfolio_name': portfolio.name,
            'report_type': report_type,
            'period_start': start_date,
            'current_value': float(current_value),
            'total_transactions': transactions.count(),
            'holdings_performance': performance_data,
            'generated_at': timezone.now()
        }
        
        # Cache report
        cache_key = f'portfolio_report_{portfolio_id}_{report_type}'
        cache.set(cache_key, report_data, timeout=3600)  # Cache for 1 hour
        
        logger.info(f"Portfolio report generated for {portfolio.name}: {report_type}")
        return report_data
        
    except Exception as e:
        logger.error(f"Error generating portfolio report {portfolio_id}: {e}")
        raise self.retry(exc=e)


@shared_task(bind=True)
def sync_external_portfolio(self, exchange_name, api_key, api_secret):
    """Sync portfolio from external exchange"""
    try:
        # This would integrate with exchange APIs
        # Implementation depends on the specific exchange
        
        logger.info(f"Syncing portfolio from {exchange_name}")
        
        # Placeholder implementation
        return {
            'exchange': exchange_name,
            'status': 'synced',
            'synced_at': timezone.now()
        }
        
    except Exception as e:
        logger.error(f"Error syncing portfolio from {exchange_name}: {e}")
        raise self.retry(exc=e)