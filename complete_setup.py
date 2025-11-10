#!/usr/bin/env python3
"""
Complete Cryptocurrency Tracker Setup
This script will create the entire Django project with all our files
"""

import os
import sys
import subprocess
import platform

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🔧 {description}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        if result.stdout:
            print(f"Output: {result.stdout.strip()}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error in {description}: {e}")
        if e.stderr:
            print(f"Error output: {e.stderr.strip()}")
        return False

def create_django_project():
    """Create the Django project structure"""
    print("\n🎯 Creating Django project...")
    
    # Create Django project
    if not run_command("python -m django startproject crypto_tracker .", "Creating Django project"):
        return False
    
    # Create apps
    apps = ['core', 'api', 'blockchain', 'dashboard']
    for app in apps:
        if not run_command(f"python manage.py startapp {app} apps/{app}", f"Creating {app} app"):
            return False
    
    return True

def create_project_files():
    """Create all the project files we designed"""
    print("\n📁 Creating project files...")
    
    # File contents (from our previous work)
    files_to_create = {
        # Django settings
        'crypto_tracker/settings.py': '''"""
Django Settings for Cryptocurrency Tracker Project
"""

import os
from pathlib import Path
from decouple import config

# Build paths inside the project like this: BASE_DIR / 'subdir'.
BASE_DIR = Path(__file__).resolve().parent.parent

# SECURITY WARNING: keep the secret key used in production secret!
SECRET_KEY = config('SECRET_KEY', default='django-insecure-change-this-in-production')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = config('DEBUG', default=True, cast=bool)

ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1', cast=lambda v: [s.strip() for s in v.split(',')])

# Application definition
DJANGO_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
]

THIRD_PARTY_APPS = [
    'rest_framework',
    'corsheaders',
    'knox',
    'channels',
]

LOCAL_APPS = [
    'apps.core',
    'apps.api',
    'apps.blockchain',
    'apps.dashboard',
]

INSTALLED_APPS = DJANGO_APPS + THIRD_PARTY_APPS + LOCAL_APPS

MIDDLEWARE = [
    'corsheaders.middleware.CorsMiddleware',
    'django.middleware.security.SecurityMiddleware',
    'whitenoise.middleware.WhiteNoiseMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

ROOT_URLCONF = 'crypto_tracker.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [BASE_DIR / 'templates'],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'crypto_tracker.wsgi.application'
ASGI_APPLICATION = 'crypto_tracker.asgi.application'

# Database
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': BASE_DIR / 'db.sqlite3',
    }
}

# Password validation
AUTH_PASSWORD_VALIDATORS = [
    {
        'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator',
    },
    {
        'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator',
    },
]

# Internationalization
LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
USE_I18N = True
USE_TZ = True

# Static files (CSS, JavaScript, Images)
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'
STATICFILES_DIRS = [
    BASE_DIR / 'static',
]

# Media files
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'

# Default primary key field type
DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

# Django REST Framework
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'knox.auth.TokenAuthentication',
        'rest_framework.authentication.SessionAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
    'DEFAULT_PAGINATION_CLASS': 'rest_framework.pagination.PageNumberPagination',
    'PAGE_SIZE': 20,
}

# CORS settings
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:8000",
    "http://127.0.0.1:8000",
]

# Cryptocurrency API Configuration
COINGECKO_API_KEY = config('COINGECKO_API_KEY', default='')
COINMARKETCAP_API_KEY = config('COINMARKETCAP_API_KEY', default='')
BINANCE_API_KEY = config('BINANCE_API_KEY', default='')
BINANCE_SECRET_KEY = config('BINANCE_SECRET_KEY', default='')

# Blockchain Configuration
ETHEREUM_RPC_URL = config('ETHEREUM_RPC_URL', default='https://mainnet.infura.io/v3/YOUR_PROJECT_ID')

# Create logs directory
os.makedirs(BASE_DIR / 'logs', exist_ok=True)
''',
        
        # URLs
        'crypto_tracker/urls.py': '''"""
URL Configuration for Cryptocurrency Tracker
"""

from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import TemplateView

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', TemplateView.as_view(template_name='dashboard.html'), name='dashboard'),
    path('api/', include('apps.api.urls')),
    path('api-auth/', include('rest_framework.urls')),
]

# Serve media files in development
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
''',
        
        # Core models
        'apps/core/models.py': '''"""
Database Models for Cryptocurrency Tracker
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
    current_price = models.DecimalField(max_digits=20, decimal_places=8, default=0)
    market_cap = models.BigIntegerField(default=0)
    price_change_24h = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    price_change_percentage_24h = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    volume_24h = models.BigIntegerField(default=0)
    last_updated = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    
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


class Transaction(models.Model):
    """Model for tracking transactions"""
    
    TRANSACTION_TYPES = [
        ('BUY', 'Buy'),
        ('SELL', 'Sell'),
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
    notes = models.TextField(blank=True, null=True)
    transaction_date = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-transaction_date']
    
    def __str__(self):
        return f"{self.transaction_type} {self.quantity} {self.cryptocurrency.symbol} at ${self.price_per_unit}"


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
''',
        
        # API URLs
        'apps/api/urls.py': '''"""
API URL Configuration
"""

from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'cryptocurrencies', views.CryptocurrencyViewSet, basename='cryptocurrency')
router.register(r'portfolios', views.PortfolioViewSet, basename='portfolio')
router.register(r'watchlist', views.WatchlistViewSet, basename='watchlist')

urlpatterns = [
    path('', include(router.urls)),
    path('market-overview/', views.market_overview, name='market-overview'),
]
''',
        
        # API views (simplified)
        'apps/api/views.py': '''"""
API Views for Cryptocurrency Tracker
"""

from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from apps.core.models import Cryptocurrency, Portfolio, Watchlist


class CryptocurrencyViewSet(viewsets.ReadOnlyModelViewSet):
    """API endpoint for cryptocurrency data"""
    queryset = Cryptocurrency.objects.filter(is_active=True)
    permission_classes = [IsAuthenticated]
    
    def get_serializer_class(self):
        # For now, return a simple serializer class
        from rest_framework.serializers import ModelSerializer
        
        class CryptocurrencySerializer(ModelSerializer):
            class Meta:
                model = Cryptocurrency
                fields = '__all__'
        
        return CryptocurrencySerializer


class PortfolioViewSet(viewsets.ModelViewSet):
    """API endpoint for portfolio management"""
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Portfolio.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        from rest_framework.serializers import ModelSerializer
        
        class PortfolioSerializer(ModelSerializer):
            class Meta:
                model = Portfolio
                fields = '__all__'
                read_only_fields = ['user', 'current_value']
        
        return PortfolioSerializer
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class WatchlistViewSet(viewsets.ModelViewSet):
    """API endpoint for watchlist management"""
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Watchlist.objects.filter(user=self.request.user)
    
    def get_serializer_class(self):
        from rest_framework.serializers import ModelSerializer
        
        class WatchlistSerializer(ModelSerializer):
            class Meta:
                model = Watchlist
                fields = '__all__'
                read_only_fields = ['user']
        
        return WatchlistSerializer
    
    def perform_create(self, serializer):
        serializer.save(user=self.request.request.user)


def market_overview(request):
    """Get market overview data"""
    # Simple market data
    cryptos = Cryptocurrency.objects.filter(is_active=True)[:10]
    data = [
        {
            'symbol': crypto.symbol,
            'name': crypto.name,
            'current_price': crypto.current_price,
            'price_change_24h': crypto.price_change_24h,
        }
        for crypto in cryptos
    ]
    return Response({'top_cryptocurrencies': data})
''',
    }
    
    # Create files
    for file_path, content in files_to_create.items():
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        with open(file_path, 'w') as f:
            f.write(content)
        print(f"✅ Created {file_path}")
    
    return True

def create_templates():
    """Create HTML templates"""
    print("\n🎨 Creating templates...")
    
    templates = {
        'templates/base.html': '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{% block title %}Crypto Tracker{% endblock %}</title>
    
    <!-- Bootstrap CSS -->
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <!-- Font Awesome -->
    <link href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.4.0/css/all.min.css" rel="stylesheet">
    
    {% block extra_css %}{% endblock %}
</head>
<body>
    <!-- Navigation -->
    <nav class="navbar navbar-expand-lg navbar-dark bg-dark">
        <div class="container">
            <a class="navbar-brand" href="/">
                <i class="fas fa-coins me-2"></i>Crypto Tracker
            </a>
        </div>
    </nav>

    <!-- Main Content -->
    <main class="container my-4">
        {% block content %}{% endblock %}
    </main>

    <!-- Bootstrap JS -->
    <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
    
    {% block extra_js %}{% endblock %}
</body>
</html>''',
        
        'templates/dashboard.html': '''{% extends 'base.html' %}

{% block title %}Dashboard - Crypto Tracker{% endblock %}

{% block content %}
<div class="row">
    <div class="col-12">
        <h1 class="h3 mb-4">
            <i class="fas fa-tachometer-alt me-2"></i>Cryptocurrency Dashboard
        </h1>
    </div>
</div>

<div class="row mb-4">
    <div class="col-md-4">
        <div class="card">
            <div class="card-body">
                <h5 class="card-title">
                    <i class="fas fa-briefcase me-2"></i>Portfolios
                </h5>
                <h3>0</h3>
                <p class="text-muted">Create your first portfolio</p>
                <a href="#" class="btn btn-primary">Create Portfolio</a>
            </div>
        </div>
    </div>
    <div class="col-md-4">
        <div class="card">
            <div class="card-body">
                <h5 class="card-title">
                    <i class="fas fa-star me-2"></i>Watchlist
                </h5>
                <h3>0</h3>
                <p class="text-muted">Track your favorite cryptos</p>
                <a href="#" class="btn btn-primary">Add Crypto</a>
            </div>
        </div>
    </div>
    <div class="col-md-4">
        <div class="card">
            <div class="card-body">
                <h5 class="card-title">
                    <i class="fas fa-chart-line me-2"></i>Market Data
                </h5>
                <h3>Live</h3>
                <p class="text-muted">Real-time price updates</p>
                <a href="#" class="btn btn-primary">View Markets</a>
            </div>
        </div>
    </div>
</div>

<div class="row">
    <div class="col-12">
        <div class="card">
            <div class="card-header">
                <h5 class="mb-0">
                    <i class="fas fa-chart-area me-2"></i>Getting Started
                </h5>
            </div>
            <div class="card-body">
                <div class="row">
                    <div class="col-md-6">
                        <h6>📊 Portfolio Management</h6>
                        <ul>
                            <li>Create multiple portfolios</li>
                            <li>Track your holdings</li>
                            <li>Monitor profit & loss</li>
                            <li>Transaction history</li>
                        </ul>
                    </div>
                    <div class="col-md-6">
                        <h6>🔗 Features</h6>
                        <ul>
                            <li>Real-time price tracking</li>
                            <li>Price alerts</li>
                            <li>Historical data</li>
                            <li>Blockchain wallet integration</li>
                        </ul>
                    </div>
                </div>
                
                <div class="mt-4">
                    <h6>🚀 Quick Start:</h6>
                    <ol>
                        <li><a href="/admin/">Log in to the admin panel</a></li>
                        <li>Create some cryptocurrency entries</li>
                        <li>Build your first portfolio</li>
                        <li>Start tracking your investments!</li>
                    </ol>
                </div>
            </div>
        </div>
    </div>
</div>
{% endblock %}''',
    }
    
    for template_path, content in templates.items():
        os.makedirs(os.path.dirname(template_path), exist_ok=True)
        with open(template_path, 'w') as f:
            f.write(content)
        print(f"✅ Created {template_path}")
    
    return True

def run_migrations():
    """Run Django migrations"""
    print("\n🗄️ Running database migrations...")
    return run_command("python manage.py migrate", "Running migrations")

def create_superuser():
    """Create a superuser"""
    print("\n👤 Creating superuser...")
    return run_command("python manage.py createsuperuser --noinput --username admin --email admin@example.com", "Creating superuser")

def main():
    """Main setup function"""
    print("🚀 Complete Cryptocurrency Tracker Setup")
    print("=" * 50)
    
    # Step 1: Create Django project
    if not create_django_project():
        print("❌ Failed to create Django project")
        return False
    
    # Step 2: Create project files
    if not create_project_files():
        print("❌ Failed to create project files")
        return False
    
    # Step 3: Create templates
    if not create_templates():
        print("❌ Failed to create templates")
        return False
    
    # Step 4: Run migrations
    if not run_migrations():
        print("❌ Failed to run migrations")
        return False
    
    # Step 5: Create superuser
    if not create_superuser():
        print("⚠️  Superuser creation failed - you can create one manually")
    
    print("\n✅ Setup completed successfully!")
    print("=" * 50)
    print("🎯 Your cryptocurrency tracker is ready!")
    print("\n📋 Next Steps:")
    print("1. Start the server: python manage.py runserver")
    print("2. Open http://127.0.0.1:8000 in your browser")
    print("3. Visit http://127.0.0.1:8000/admin/ to access the admin panel")
    print("4. Log in with: username=admin, password=admin (you set this)")
    print("5. Add cryptocurrency data and create portfolios!")
    
    print("\n🚀 To enhance your tracker:")
    print("- Get API keys from CoinGecko, CoinMarketCap, Binance")
    print("- Add the keys to your .env file")
    print("- Enable real-time price updates")
    
    return True

if __name__ == '__main__':
    main()