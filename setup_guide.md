# Cryptocurrency Tracker - Complete Setup Guide

## 🚀 Quick Start Guide

### Prerequisites
- Python 3.8+
- PostgreSQL 12+
- Redis 6+
- Node.js 16+ (for frontend tools)
- Git

### Step 1: Clone and Setup Project

```bash
# Clone the repository
git clone <your-repo-url>
cd crypto_tracker

# Run the automated setup script
python setup_project.py
```

### Step 2: Environment Configuration

Create a `.env` file in the project root:

```bash
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Configuration
DB_NAME=crypto_tracker
DB_USER=postgres
DB_PASSWORD=your-db-password
DB_HOST=localhost
DB_PORT=5432

# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# Cryptocurrency API Keys
COINGECKO_API_KEY=your-coingecko-api-key
COINMARKETCAP_API_KEY=your-coinmarketcap-api-key
BINANCE_API_KEY=your-binance-api-key
BINANCE_SECRET_KEY=your-binance-secret-key

# Blockchain Configuration
ETHEREUM_RPC_URL=https://mainnet.infura.io/v3/your-infura-project-id
ETHEREUM_TESTNET_RPC_URL=https://sepolia.infura.io/v3/your-infura-project-id

# Email Configuration (for alerts)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
EMAIL_USE_TLS=True

# Wallet Encryption
WALLET_ENCRYPTION_KEY=your-32-byte-encryption-key
```

### Step 3: Database Setup

```bash
# Create database
createdb crypto_tracker

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Create initial data
python scripts/seed_data.py
```

### Step 4: Start Services

```bash
# Terminal 1: Start Redis
redis-server

# Terminal 2: Start Celery Worker
celery -A crypto_tracker worker -l info

# Terminal 3: Start Celery Beat (scheduler)
celery -A crypto_tracker beat -l info

# Terminal 4: Start Django Development Server
python manage.py runserver
```

### Step 5: Access the Application

- **Web Interface**: http://127.0.0.1:8000
- **Admin Panel**: http://127.0.0.1:8000/admin
- **API Documentation**: http://127.0.0.1:8000/api/docs

## 🔧 Detailed Configuration

### Database Setup

#### PostgreSQL Installation

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install postgresql postgresql-contrib

# macOS (using Homebrew)
brew install postgresql
brew services start postgresql

# Create database user
sudo -u postgres createuser --interactive
# Follow prompts to create your user

# Create database
createdb crypto_tracker
```

#### Redis Installation

```bash
# Ubuntu/Debian
sudo apt install redis-server

# macOS (using Homebrew)
brew install redis
brew services start redis

# Start Redis server
redis-server
```

### API Keys Setup

#### CoinGecko API
1. Visit [CoinGecko API](https://www.coingecko.com/en/api)
2. Sign up for a free account
3. Get your API key from the dashboard
4. Add to `.env` file

#### CoinMarketCap API
1. Visit [CoinMarketCap API](https://coinmarketcap.com/api/)
2. Sign up for a free tier
3. Get your API key
4. Add to `.env` file

#### Binance API
1. Visit [Binance API](https://www.binance.com/en/my/settings/api-management)
2. Create API key
3. Note both API Key and Secret Key
4. Add to `.env` file

#### Ethereum RPC (Infura)
1. Visit [Infura](https://infura.io/)
2. Create a free account
3. Create a new project
4. Get your Project ID
5. Add to `.env` file

### Email Configuration (Gmail)

1. Enable 2-Factor Authentication on your Gmail account
2. Generate an App Password:
   - Go to Google Account settings
   - Security → 2-Step Verification → App passwords
   - Generate a new app password
3. Add email settings to `.env` file

### Security Configuration

#### Generate Encryption Key
```python
from cryptography.fernet import Fernet
key = Fernet.generate_key()
print(key.decode())
```

#### Django Secret Key
```python
from django.core.management.utils import get_random_secret_key
print(get_random_secret_key())
```

## 📊 Data Collection and Seeds

### Seed Initial Data
```bash
python scripts/seed_data.py
```

This script will:
- Create sample cryptocurrencies
- Set up historical price data
- Create demo portfolios
- Add sample transactions

### Manual Data Import
```python
# Import top 100 cryptocurrencies
python manage.py shell
>>> from apps.core.services import CryptoPriceService
>>> price_service = CryptoPriceService()
>>> cryptos = price_service.get_top_cryptocurrencies(100)
>>> # Script will save to database
```

## 🔄 Background Tasks Setup

### Celery Configuration
The project uses Celery for:
- Price updates every minute
- Alert checking every 5 minutes
- Historical data collection every hour
- Portfolio rebalancing (daily)

### Task Monitoring
```bash
# Install Flower for task monitoring
pip install flower

# Start Flower
celery -A crypto_tracker flower

# Access Flower dashboard
# http://127.0.0.1:5555
```

## 🌐 Production Deployment

### Docker Setup

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  db:
    image: postgres:13
    environment:
      POSTGRES_DB: crypto_tracker
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:6-alpine
    ports:
      - "6379:6379"

  web:
    build: .
    command: gunicorn crypto_tracker.wsgi:application --bind 0.0.0.0:8000
    volumes:
      - .:/app
    ports:
      - "8000:8000"
    depends_on:
      - db
      - redis
    environment:
      - DEBUG=False

  worker:
    build: .
    command: celery -A crypto_tracker worker -l info
    volumes:
      - .:/app
    depends_on:
      - db
      - redis

  beat:
    build: .
    command: celery -A crypto_tracker beat -l info
    volumes:
      - .:/app
    depends_on:
      - db
      - redis

volumes:
  postgres_data:
```

### Environment Variables for Production
```bash
# Security
DEBUG=False
SECRET_KEY=your-production-secret-key
ALLOWED_HOSTS=yourdomain.com,www.yourdomain.com

# Database (use production credentials)
DB_NAME=crypto_tracker_prod
DB_USER=crypto_user
DB_PASSWORD=strong-production-password

# SSL/HTTPS
SECURE_SSL_REDIRECT=True
SECURE_HSTS_SECONDS=31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS=True
SECURE_HSTS_PRELOAD=True
```

## 🧪 Testing

### Run Tests
```bash
# Run all tests
python manage.py test

# Run specific app tests
python manage.py test apps.core

# Run with coverage
coverage run --source='.' manage.py test
coverage report
```

### Test API Endpoints
```bash
# Test authentication
curl -X POST http://127.0.0.1:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{"username": "youruser", "password": "yourpass"}'

# Test cryptocurrency endpoints
curl -H "Authorization: Token your-token" \
  http://127.0.0.1:8000/api/cryptocurrencies/

# Test portfolio endpoints
curl -H "Authorization: Token your-token" \
  http://127.0.0.1:8000/api/portfolios/
```

## 🔍 Monitoring and Logging

### Log Files
- Django logs: `logs/django.log`
- Celery logs: Check terminal output
- Error logs: `logs/errors.log`

### Monitoring Setup
```bash
# Install monitoring tools
pip install django-debug-toolbar
pip install sentry-sdk

# Add to settings.py for Sentry
import sentry_sdk
from sentry_sdk.integrations.django import DjangoIntegration

sentry_sdk.init(
    dsn="your-sentry-dsn",
    integrations=[DjangoIntegration()],
    traces_sample_rate=1.0,
    send_default_pii=True
)
```

## 📱 Mobile App Setup

### Progressive Web App
The application includes PWA support:
1. Access the web app on mobile
2. Add to home screen from browser menu
3. Works offline with cached data

### React Native (Optional)
```bash
# Install React Native CLI
npm install -g react-native-cli

# Create mobile app
npx react-native init CryptoTrackerMobile
```

## 🎯 Common Issues and Solutions

### Database Connection Issues
```bash
# Check PostgreSQL status
sudo systemctl status postgresql

# Restart PostgreSQL
sudo systemctl restart postgresql

# Check connection
psql -h localhost -U postgres -d crypto_tracker
```

### Redis Connection Issues
```bash
# Check Redis status
redis-cli ping

# Restart Redis
sudo systemctl restart redis

# Check logs
sudo tail -f /var/log/redis/redis-server.log
```

### API Rate Limits
- Use caching to reduce API calls
- Implement exponential backoff
- Upgrade API plans if needed

### Celery Tasks Not Running
```bash
# Check worker status
celery -A crypto_tracker inspect active

# Clear queue
celery -A crypto_tracker purge

# Restart workers
pkill -f celery
celery -A crypto_tracker worker -l info
```

## 📚 API Documentation

### Authentication
All API endpoints require authentication:
- Session authentication (web)
- Token authentication (API clients)

### Main Endpoints
- `GET /api/cryptocurrencies/` - List cryptocurrencies
- `GET /api/portfolios/` - User portfolios
- `POST /api/portfolios/` - Create portfolio
- `GET /api/watchlist/` - User watchlist
- `POST /api/alerts/` - Create price alert
- `GET /api/market-overview/` - Market data

### WebSocket
- `ws://localhost:8000/ws/prices/` - Real-time price updates

## 🚀 Performance Optimization

### Database Optimization
```sql
-- Create indexes for better performance
CREATE INDEX idx_crypto_symbol ON core_cryptocurrency(symbol);
CREATE INDEX idx_portfolio_user ON core_portfolio(user_id);
CREATE INDEX idx_transaction_date ON core_transaction(transaction_date);
```

### Caching Strategy
- Redis for session storage
- API response caching (1-5 minutes)
- Database query caching

### Frontend Optimization
- Lazy load charts
- Debounce search inputs
- Implement pagination
- Use CDN for static assets

## 🛠️ Maintenance

### Regular Tasks
```bash
# Backup database
pg_dump crypto_tracker > backup.sql

# Clear old logs
find logs/ -name "*.log" -mtime +30 -delete

# Update cryptocurrency data
python manage.py refresh_crypto_data

# Clean up cache
python manage.py clear_cache
```

### Security Updates
```bash
# Update dependencies
pip install --upgrade -r requirements.txt

# Check for vulnerabilities
pip-audit

# Run security checks
python manage.py check --deploy
```

## 📞 Support

For issues and questions:
1. Check the logs in `logs/` directory
2. Review the troubleshooting section
3. Create an issue on GitHub
4. Contact development team

---

## 🎉 You're Ready!

Your cryptocurrency tracker is now set up and running! The application includes:
- Real-time price tracking
- Portfolio management
- Price alerts
- Blockchain wallet integration
- Historical data analysis
- Mobile-responsive design
- REST API for integrations

Start by creating your first portfolio and adding some cryptocurrencies to track!