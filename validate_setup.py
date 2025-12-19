#!/usr/bin/env python3
"""
Configuration Validator
Checks that the application is properly configured before running
"""

import os
import sys
from pathlib import Path


def check_python_version():
    """Check Python version is 3.8+"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("Python 3.8+ required")
        print(f"   Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    return True


def check_dependencies():
    """Check that required packages are installed"""
    required_packages = [
        'google.generativeai',
        'streamlit',
        'pandas',
        'plotly'
    ]

    missing = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print(f"{package} installed")
        except ImportError:
            print(f"{package} not installed")
            missing.append(package)

    if missing:
        print("\nInstall missing packages with:")
        print("   pip install -r requirements.txt")
        return False

    return True


def check_api_key():
    """Check if API key is configured"""
    api_key = os.getenv('GEMINI_API_KEY')

    if api_key and api_key != 'your_api_key_here':
        print(f"API key configured ({len(api_key)} characters)")
        return True
    else:
        print(" GEMINI_API_KEY not set or using placeholder")
        print("   Set it in .env file or environment variable")
        print("   Get key at: https://makersuite.google.com/app/apikey")
        return False


def check_files():
    """Check that required files exist"""
    required_files = [
        'main.py',
        'dashboard.py',
        'gemini_service.py',
        'prompt_builder.py',
        'requirements.txt'
    ]

    all_exist = True
    for file in required_files:
        if Path(file).exists():
            print(f"{file} exists")
        else:
            print(f"{file} missing")
            all_exist = False

    return all_exist


def check_env_file():
    """Check if .env file exists"""
    if Path('.env').exists():
        print(".env file exists")
        return True
    else:
        print(" .env file not found")
        print("  Copy .env.example to .env")
        print("   cp .env.example .env")
        return False


def main():
    """Run all validation checks"""
    print("Validating Application Configuration\n")
    print("=" * 50)

    # Load .env if it exists
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass

    checks = [
        ("Python Version", check_python_version),
        ("Required Files", check_files),
        ("Environment File", check_env_file),
        ("Dependencies", check_dependencies),
        ("API Key", check_api_key)
    ]

    results = []

    for name, check_func in checks:
        print(f"\n Checking {name}...")
        result = check_func()
        results.append(result)

    print("\n" + "=" * 50)

    if all(results):
        print("\nAll checks passed! Ready to run the application.")
        print("\n Start the dashboard with:")
        print("   streamlit run main.py")
        return 0
    else:
        print("\n Some checks failed. Please fix the issues above.")
        print("\nSee README.md or QUICKSTART.md for help")
        return 1


if __name__ == "__main__":
    sys.exit(main())
