#!/usr/bin/env python3
"""
Python Setup Fix for Cryptocurrency Tracker
This script fixes the distutils issue and sets up the project properly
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
            print(f"Error output: {e.stderr}")
        return False

def check_python_version():
    """Check Python version and provide recommendations"""
    print("🐍 Checking Python version...")
    version = sys.version_info
    print(f"Current Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major == 3 and version.minor >= 12:
        print("⚠️  Python 3.12+ detected. Some packages may have compatibility issues.")
        print("💡 Recommendation: Use Python 3.9-3.11 for best compatibility")
        return False
    elif version.major == 3 and version.minor >= 9:
        print("✅ Python version is compatible")
        return True
    else:
        print("⚠️  Python version may be too old. Recommendation: Use Python 3.9+")
        return False

def fix_distutils_issue():
    """Fix the distutils issue for Python 3.12+"""
    print("\n🛠️  Fixing distutils issue...")
    
    # Try to install setuptools which should provide distutils
    if not run_command("python -m pip install --upgrade setuptools", "Upgrading setuptools"):
        print("❌ Failed to upgrade setuptools")
        return False
    
    # Try installing distutils directly (for newer Python versions)
    if not run_command("python -m pip install distutils", "Installing distutils"):
        print("⚠️  distutils package not available, but setuptools should work")
    
    return True

def create_requirements_stable():
    """Create a stable requirements.txt file"""
    print("\n📦 Creating stable requirements file...")
    
    requirements_stable = """# Django Core
Django==4.2.7
djangorestframework==3.14.0
django-cors-headers==4.3.1
django-environ==0.11.2

# Database
psycopg2-binary==2.9.9
redis==5.0.1
django-redis==5.4.0

# API and Data Processing
requests==2.31.0
pandas==2.1.3
numpy==1.25.2

# Blockchain and Cryptocurrency
web3==6.11.3
eth-account==0.9.0
python-binance==1.0.17
ccxt==4.1.48

# Real-time and WebSocket
channels==4.0.0
channels-redis==4.1.0
daphne==4.0.0

# Authentication and Security
django-rest-knox==4.2.0
cryptography==41.0.7
PyJWT==2.8.0

# Background Tasks
celery==5.3.4
celery-beat==2.5.0

# Data Visualization
plotly==5.17.0

# Development and Testing
pytest==7.4.3
pytest-django==4.6.0
coverage==7.3.2
black==23.11.0

# Production
gunicorn==21.2.0
whitenoise==6.6.0

# Utilities
python-decouple==3.8
schedule==1.2.0
websocket-client==1.6.4

# Fix for Python 3.12+ compatibility
setuptools>=69.0.0
"""
    
    with open('requirements_stable.txt', 'w') as f:
        f.write(requirements_stable)
    
    print("✅ Created requirements_stable.txt")

def install_dependencies():
    """Install dependencies with stable versions"""
    print("\n📦 Installing dependencies...")
    
    # Create virtual environment if it doesn't exist
    if not os.path.exists('env'):
        if not run_command("python -m venv env", "Creating virtual environment"):
            return False
    
    # Determine pip command based on OS
    if platform.system() == "Windows":
        pip_command = "env\\Scripts\\pip"
        python_command = "env\\Scripts\\python"
    else:
        pip_command = "./env/bin/pip"
        python_command = "./env/bin/python"
    
    # Upgrade pip first
    if not run_command(f"{pip_command} install --upgrade pip", "Upgrading pip"):
        print("⚠️  Failed to upgrade pip, continuing...")
    
    # Install setuptools first to fix distutils
    if not run_command(f"{pip_command} install --upgrade setuptools", "Installing setuptools"):
        print("⚠️  Failed to install setuptools")
    
    # Install stable requirements
    if not run_command(f"{pip_command} install -r requirements_stable.txt", "Installing dependencies"):
        print("❌ Failed to install dependencies")
        return False
    
    return True

def create_django_project():
    """Create Django project and apps"""
    print("\n🎯 Creating Django project...")
    
    if platform.system() == "Windows":
        django_command = "env\\Scripts\\django-admin"
        python_command = "env\\Scripts\\python"
    else:
        django_command = "./env/bin/django-admin"
        python_command = "./env/bin/python"
    
    # Create Django project
    if not run_command(f"{django_command} startproject crypto_tracker .", "Creating Django project"):
        return False
    
    # Create apps
    apps = ['core', 'api', 'blockchain', 'dashboard']
    for app in apps:
        if not run_command(f"{python_command} manage.py startapp {app} apps/{app}", f"Creating {app} app"):
            return False
    
    return True

def setup_environment_file():
    """Create environment file template"""
    print("\n⚙️  Creating environment file template...")
    
    env_content = """# Django Settings
SECRET_KEY=django-insecure-change-this-in-production-very-important
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Configuration
DB_NAME=crypto_tracker
DB_USER=postgres
DB_PASSWORD=your-password-here
DB_HOST=localhost
DB_PORT=5432

# Redis Configuration
REDIS_URL=redis://localhost:6379/0

# Cryptocurrency API Keys (Get these from the respective websites)
COINGECKO_API_KEY=your-coingecko-api-key
COINMARKETCAP_API_KEY=your-coinmarketcap-api-key
BINANCE_API_KEY=your-binance-api-key
BINANCE_SECRET_KEY=your-binance-secret-key

# Blockchain Configuration
ETHEREUM_RPC_URL=https://mainnet.infura.io/v3/your-infura-project-id
ETHEREUM_TESTNET_RPC_URL=https://sepolia.infura.io/v3/your-infura-project-id

# Email Configuration (optional, for alerts)
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_HOST_USER=your-email@gmail.com
EMAIL_HOST_PASSWORD=your-app-password
EMAIL_USE_TLS=True

# Wallet Encryption
WALLET_ENCRYPTION_KEY=generate-32-byte-key-here
"""
    
    with open('.env.template', 'w') as f:
        f.write(env_content)
    
    print("✅ Created .env.template - copy to .env and fill in your values")

def create_startup_script():
    """Create startup script for the application"""
    print("\n🚀 Creating startup script...")
    
    if platform.system() == "Windows":
        script_content = """@echo off
echo Starting Cryptocurrency Tracker...

echo Starting Redis...
start "Redis" redis-server

echo Starting Celery Worker...
start "Celery Worker" cmd /k "env\\Scripts\\celery -A crypto_tracker worker -l info"

echo Starting Celery Beat...
start "Celery Beat" cmd /k "env\\Scripts\\celery -A crypto_tracker beat -l info"

echo Starting Django Server...
start "Django Server" cmd /k "env\\Scripts\\python manage.py runserver"

echo All services started!
echo Open http://127.0.0.1:8000 in your browser
pause
"""
        script_name = "start_crypto_tracker.bat"
    else:
        script_content = """#!/bin/bash

echo "Starting Cryptocurrency Tracker..."

# Start Redis
echo "Starting Redis..."
redis-server --daemonize yes

# Start Celery Worker
echo "Starting Celery Worker..."
./env/bin/celery -A crypto_tracker worker -l info &

# Start Celery Beat
echo "Starting Celery Beat..."
./env/bin/celery -A crypto_tracker beat -l info &

# Start Django Server
echo "Starting Django Server..."
./env/bin/python manage.py runserver

echo "All services started!"
echo "Open http://127.0.0.1:8000 in your browser"
"""
        script_name = "start_crypto_tracker.sh"
    
    with open(script_name, 'w') as f:
        f.write(script_content)
    
    if platform.system() != "Windows":
        os.chmod(script_name, 0o755)
    
    print(f"✅ Created {script_name}")

def main():
    """Main setup function"""
    print("🚀 Cryptocurrency Tracker Setup with Python Fix")
    print("=" * 60)
    
    # Check Python version
    python_compatible = check_python_version()
    
    # Fix distutils issue
    if not fix_distutils_issue():
        print("❌ Failed to fix distutils issue")
        return False
    
    # Create stable requirements
    create_requirements_stable()
    
    # Install dependencies
    if not install_dependencies():
        print("❌ Failed to install dependencies")
        return False
    
    # Create Django project
    if not create_django_project():
        print("❌ Failed to create Django project")
        return False
    
    # Setup environment file
    setup_environment_file()
    
    # Create startup script
    create_startup_script()
    
    print("\n✅ Setup completed successfully!")
    print("\n📋 Next Steps:")
    print("1. Copy .env.template to .env and fill in your API keys")
    print("2. Install and start PostgreSQL and Redis")
    print("3. Create database: createdb crypto_tracker")
    print("4. Run migrations: python manage.py migrate")
    print("5. Create superuser: python manage.py createsuperuser")
    print("6. Run startup script:")
    if platform.system() == "Windows":
        print("   start_crypto_tracker.bat")
    else:
        print("   ./start_crypto_tracker.sh")
    print("7. Open http://127.0.0.1:8000 in your browser")
    
    if not python_compatible:
        print("\n⚠️  Note: You're using Python 3.12+. Consider using Python 3.9-3.11 for better package compatibility.")

if __name__ == '__main__':
    main()