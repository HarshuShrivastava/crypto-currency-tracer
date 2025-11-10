#!/usr/bin/env python3
"""
Quick Fix for distutils Issue
Run this script to fix the immediate problem
"""

import subprocess
import sys
import os

def run_command(command):
    """Run a command and return success status"""
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ Command succeeded: {command}")
        if result.stdout:
            print(f"Output: {result.stdout.strip()}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Command failed: {command}")
        if e.stderr:
            print(f"Error: {e.stderr.strip()}")
        return False

def main():
    print("🔧 Quick Fix for distutils Issue")
    print("=" * 40)
    
    # Method 1: Install setuptools (most likely to work)
    print("\n1. Installing/Upgrading setuptools...")
    if run_command(f"{sys.executable} -m pip install --upgrade setuptools"):
        print("✅ setuptools installed successfully")
    else:
        print("❌ setuptools installation failed")
    
    # Method 2: Install distutils if available
    print("\n2. Attempting to install distutils...")
    if run_command(f"{sys.executable} -m pip install distutils"):
        print("✅ distutils installed successfully")
    else:
        print("⚠️  distutils not available (normal for Python 3.12+)")
    
    # Method 3: Install alternative packages
    print("\n3. Installing alternative packages...")
    packages = [
        "wheel",
        "build",
        "pyproject-hooks"
    ]
    
    for package in packages:
        if run_command(f"{sys.executable} -m pip install {package}"):
            print(f"✅ {package} installed")
        else:
            print(f"❌ {package} failed to install")
    
    # Method 4: Try using a requirements file with compatible versions
    print("\n4. Creating compatible requirements file...")
    
    requirements = """Django==4.2.7
djangorestframework==3.14.0
django-cors-headers==4.3.1
requests==2.31.0
psycopg2-binary==2.9.9
redis==5.0.1
web3==6.11.3
celery==5.3.4
channels==4.0.0
cryptography==41.0.7
setuptools>=69.0.0
wheel>=0.41.0
"""
    
    with open('requirements_fixed.txt', 'w') as f:
        f.write(requirements)
    
    print("✅ Created requirements_fixed.txt")
    
    # Try installing with the fixed requirements
    print("\n5. Installing with fixed requirements...")
    if run_command(f"{sys.executable} -m pip install -r requirements_fixed.txt"):
        print("✅ Dependencies installed successfully!")
    else:
        print("❌ Still having issues. See below for alternative solutions.")
    
    print("\n" + "=" * 40)
    print("🎯 SOLUTIONS:")
    print("\nOption 1: Use Python 3.9-3.11 (Recommended)")
    print("  - Install Python 3.11 from python.org")
    print("  - Create virtual environment with Python 3.11")
    print("  - Run: python3.11 -m venv env")
    print("  - Activate and install requirements")
    
    print("\nOption 2: Continue with Python 3.12+")
    print("  - Use requirements_fixed.txt instead of requirements.txt")
    print("  - Most packages should work with setuptools fix")
    
    print("\nOption 3: Use conda environment")
    print("  - conda create -n crypto_tracker python=3.11")
    print("  - conda activate crypto_tracker")
    print("  - pip install -r requirements_fixed.txt")
    
    print("\nOption 4: Run the complete fix script")
    print("  python fix_python_setup.py")

if __name__ == '__main__':
    main()