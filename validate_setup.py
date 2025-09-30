#!/usr/bin/env python3
"""
Setup validation script for Geo Agent.
This script validates that the installation was successful.
"""

import sys
import os
import importlib.util
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible."""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        return False, f"Python 3.8+ required, found {version.major}.{version.minor}"
    return True, f"Python {version.major}.{version.minor}.{version.micro}"

def check_virtual_environment():
    """Check if running in virtual environment."""
    return hasattr(sys, 'real_prefix') or (hasattr(sys, 'base_prefix') and sys.base_prefix != sys.prefix)

def check_directories():
    """Check if required directories exist."""
    required_dirs = ['src', 'data', 'logs', 'cache', 'examples']
    missing_dirs = []
    for dir_name in required_dirs:
        if not Path(dir_name).exists():
            missing_dirs.append(dir_name)
    return len(missing_dirs) == 0, missing_dirs

def check_dependencies():
    """Check if key dependencies are installed."""
    key_packages = [
        'openai', 'anthropic', 'langchain', 'geopandas', 
        'pandas', 'numpy', 'requests', 'sqlalchemy', 
        'pydantic', 'networkx'
    ]
    
    missing_packages = []
    for package in key_packages:
        if importlib.util.find_spec(package) is None:
            missing_packages.append(package)
    
    return len(missing_packages) == 0, missing_packages

def check_configuration():
    """Check if configuration can be loaded."""
    try:
        sys.path.append('src')
        from src.core.config import AgentConfig
        config = AgentConfig()
        return True, "Configuration loaded successfully"
    except Exception as e:
        return False, str(e)

def check_env_file():
    """Check if .env file exists and has basic structure."""
    env_path = Path('.env')
    if not env_path.exists():
        return False, ".env file not found"
    
    try:
        with open('.env', 'r') as f:
            content = f.read()
            required_keys = ['OPENAI_API_KEY', 'CORE_STACK_API_KEY']
            missing_keys = []
            for key in required_keys:
                if key not in content:
                    missing_keys.append(key)
            
            if missing_keys:
                return False, f"Missing keys in .env: {', '.join(missing_keys)}"
            
            return True, "Environment file exists with required keys"
    except Exception as e:
        return False, f"Error reading .env file: {e}"

def main():
    """Run all validation checks."""
    print("🔍 Geo Agent Setup Validation")
    print("=" * 50)
    
    checks = [
        ("Python Version", check_python_version),
        ("Virtual Environment", lambda: (check_virtual_environment(), "Active" if check_virtual_environment() else "Not detected")),
        ("Required Directories", check_directories),
        ("Dependencies", check_dependencies),
        ("Environment File", check_env_file),
        ("Configuration", check_configuration),
    ]
    
    all_passed = True
    
    for check_name, check_func in checks:
        try:
            passed, message = check_func()
            status = "✅" if passed else "❌"
            print(f"{status} {check_name}: {message}")
            if not passed:
                all_passed = False
        except Exception as e:
            print(f"❌ {check_name}: Error during check - {e}")
            all_passed = False
    
    print("=" * 50)
    
    if all_passed:
        print("🎉 All checks passed! Your Geo Agent setup is ready.")
        print("\n📋 Next steps:")
        print("1. Configure your API keys in .env file")
        print("2. Run: python basic_demo.py")
        print("3. Explore examples in the examples/ directory")
    else:
        print("⚠️  Some checks failed. Please review the issues above.")
        print("\n🔧 Common fixes:")
        print("1. Make sure you're in the virtual environment: source venv/bin/activate")
        print("2. Install dependencies: pip install -r requirements.txt")
        print("3. Create missing directories: mkdir -p data logs cache")
        print("4. Copy environment file: cp .env.example .env")
        
    return 0 if all_passed else 1

if __name__ == "__main__":
    sys.exit(main())