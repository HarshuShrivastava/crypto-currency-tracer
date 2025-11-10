#!/usr/bin/env python3
"""
Cryptocurrency Tracker Project Setup Script
This script automates the entire project setup process
"""

import os
import subprocess
import sys
from pathlib import Path

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"\n🔧 {description}")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return result.stdout
    except subprocess.CalledProcessError as e:
        print(f"❌ Error in {description}: {e}")
        print(f"Error output: {e.stderr}")
        sys.exit(1)

def create_project_structure():
    """Create the complete project directory structure"""
    print("\n📁 Creating project structure...")
    
    directories = [
        'crypto_tracker',
        'apps',
        'apps/core',
        'apps/api', 
        'apps/blockchain',
        'apps/dashboard',
        'templates',
        'templates/components',
        'static',
        'static/css',
        'static/js',
        'static/images',
        'media',
        'scripts',
        'docs'
    ]
    
    for directory in directories:
        Path(directory).mkdir(parents=True, exist_ok=True)
        # Create __init__.py files for Python packages
        if directory.startswith('apps/'):
            init_file = Path(directory) / '__init__.py'
            init_file.touch()

def setup_virtual_environment():
    """Create and activate virtual environment"""
    print("\n🐍 Setting up virtual environment...")
    
    if not Path('env').exists():
        run_command('python -m venv env', 'Creating virtual environment')
    
    print("📦 Installing dependencies...")
    pip_command = './env/bin/pip install -r requirements.txt'
    if os.name == 'nt':  # Windows
        pip_command = 'env\\Scripts\\pip install -r requirements.txt'
    
    run_command(pip_command, 'Installing Python packages')

def create_django_project():
    """Create Django project and apps"""
    print("\n🎯 Creating Django project...")
    
    # Create Django project
    django_command = './env/bin/django-admin startproject crypto_tracker .'
    if os.name == 'nt':  # Windows
        django_command = 'env\\Scripts\\django-admin startproject crypto_tracker .'
    
    run_command(django_command, 'Creating Django project')
    
    # Create Django apps
    apps = ['core', 'api', 'blockchain', 'dashboard']
    for app in apps:
        app_command = f'./env/bin/python manage.py startapp {app} apps/{app}'
        if os.name == 'nt':
            app_command = f'env\\Scripts\\python manage.py startapp {app} apps/{app}'
        run_command(app_command, f'Creating {app} app')

def main():
    """Main setup function"""
    print("🚀 Starting Cryptocurrency Tracker Project Setup")
    print("=" * 50)
    
    # Step 1: Create project structure
    create_project_structure()
    
    # Step 2: Setup virtual environment and dependencies
    setup_virtual_environment()
    
    # Step 3: Create Django project and apps
    create_django_project()
    
    print("\n🎉 Project setup completed successfully!")
    print("\n📋 Next Steps:")
    print("1. Activate virtual environment:")
    print("   - Linux/Mac: source env/bin/activate")
    print("   - Windows: env\\Scripts\\activate")
    print("2. Run migrations: python manage.py migrate")
    print("3. Create superuser: python manage.py createsuperuser")
    print("4. Start development server: python manage.py runserver")
    print("5. Open http://127.0.0.1:8000/ in your browser")

if __name__ == '__main__':
    main()