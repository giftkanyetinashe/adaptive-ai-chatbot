#!/usr/bin/env python3
"""
Setup Script for Adaptive AI Chatbot
Automates installation and initial setup
"""

import subprocess
import sys
import os
from pathlib import Path


def run_command(command, description=""):
    """Run a command and handle errors"""
    print(f"🔧 {description}")
    try:
        result = subprocess.run(command, shell=True, check=True, 
                              capture_output=True, text=True)
        if result.stdout:
            print(f"   ✅ {result.stdout.strip()}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"   ❌ Error: {e.stderr.strip()}")
        return False


def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 7):
        print("❌ Python 3.7 or higher is required!")
        print(f"   Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    
    print(f"✅ Python version {version.major}.{version.minor}.{version.micro} is compatible")
    return True


def install_requirements():
    """Install required packages"""
    print("📦 Installing required packages...")
    
    requirements_file = Path(__file__).parent / "requirements.txt"
    if not requirements_file.exists():
        print("❌ requirements.txt not found!")
        return False
    
    return run_command(f"{sys.executable} -m pip install -r {requirements_file}", 
                      "Installing dependencies from requirements.txt")


def download_textblob_corpora():
    """Download TextBlob corpora for sentiment analysis"""
    print("📚 Downloading TextBlob corpora...")
    return run_command(f"{sys.executable} -m textblob.download_corpora", 
                      "Downloading language models")


def create_data_directory():
    """Create data directory for storing user profiles"""
    data_dir = Path(__file__).parent / "chatbot_data"
    if not data_dir.exists():
        data_dir.mkdir()
        print("✅ Created chatbot_data directory")
    else:
        print("✅ Data directory already exists")
    return True


def run_tests():
    """Run test suite to verify installation"""
    print("🧪 Running test suite...")
    test_file = Path(__file__).parent / "test_chatbot.py"
    if not test_file.exists():
        print("⚠️  Test file not found, skipping tests")
        return True
    
    return run_command(f"{sys.executable} {test_file}", 
                      "Running comprehensive tests")


def main():
    """Main setup function"""
    print("🤖 Adaptive AI Chatbot Setup")
    print("=" * 40)
    
    success_steps = []
    
    # Check Python version
    if check_python_version():
        success_steps.append("✅ Python version check")
    else:
        print("\n❌ Setup failed: Incompatible Python version")
        return False
    
    # Install requirements
    if install_requirements():
        success_steps.append("✅ Package installation")
    else:
        print("\n⚠️  Package installation failed, but continuing...")
    
    # Download TextBlob corpora
    if download_textblob_corpora():
        success_steps.append("✅ TextBlob corpora download")
    else:
        print("\n⚠️  TextBlob download failed, but continuing...")
    
    # Create data directory
    if create_data_directory():
        success_steps.append("✅ Data directory creation")
    
    # Run tests
    print("\n" + "=" * 40)
    print("🧪 TESTING PHASE")
    print("=" * 40)
    
    if run_tests():
        success_steps.append("✅ Test suite passed")
    else:
        print("\n⚠️  Some tests failed, but setup can continue")
    
    # Print results
    print("\n" + "=" * 40)
    print("📋 SETUP RESULTS")
    print("=" * 40)
    
    for step in success_steps:
        print(step)
    
    print("\n🚀 GETTING STARTED")
    print("=" * 40)
    print("Option 1 - Web Interface (Recommended):")
    print("   streamlit run streamlit_app.py")
    print("   Then open: http://localhost:8501")
    print()
    print("Option 2 - Command Line:")
    print("   python adaptive_chatbot.py")
    print()
    print("📖 For detailed instructions, see README.md")
    
    return True


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Setup interrupted by user")
    except Exception as e:
        print(f"\n\n❌ Unexpected error during setup: {e}")
        print("Please check the README.md for manual installation instructions")
