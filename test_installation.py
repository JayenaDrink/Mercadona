#!/usr/bin/env python3
"""
Test script to verify the Mercadona Ticket Analyzer installation
"""

import sys
import importlib
import os

def test_imports():
    """Test if all required modules can be imported"""
    print("🔍 Testing Python imports...")
    
    required_modules = [
        'flask',
        'google.auth',
        'google.oauth2',
        'google_auth_oauthlib',
        'googleapiclient',
        'PyPDF2',
        'pandas',
        'sqlite3'
    ]
    
    failed_imports = []
    
    for module in required_modules:
        try:
            importlib.import_module(module)
            print(f"  ✅ {module}")
        except ImportError as e:
            print(f"  ❌ {module}: {e}")
            failed_imports.append(module)
    
    return len(failed_imports) == 0

def test_files():
    """Test if all required files exist"""
    print("\n📁 Testing file structure...")
    
    required_files = [
        'app.py',
        'config.py',
        'gmail_client.py',
        'pdf_parser.py',
        'database.py',
        'requirements.txt',
        'templates/base.html',
        'templates/index.html',
        'templates/monthly.html',
        'templates/items.html',
        'templates/tickets.html',
        'templates/ticket_detail.html',
        'templates/setup.html'
    ]
    
    missing_files = []
    
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"  ✅ {file_path}")
        else:
            print(f"  ❌ {file_path}")
            missing_files.append(file_path)
    
    return len(missing_files) == 0

def test_database():
    """Test database initialization"""
    print("\n🗄️  Testing database...")
    
    try:
        from database import DatabaseManager
        db = DatabaseManager('test.db')
        print("  ✅ Database initialization successful")
        
        # Clean up test database
        if os.path.exists('test.db'):
            os.remove('test.db')
        
        return True
    except Exception as e:
        print(f"  ❌ Database error: {e}")
        return False

def test_pdf_parser():
    """Test PDF parser initialization"""
    print("\n📄 Testing PDF parser...")
    
    try:
        from pdf_parser import MercadonaTicketParser
        parser = MercadonaTicketParser()
        print("  ✅ PDF parser initialization successful")
        return True
    except Exception as e:
        print(f"  ❌ PDF parser error: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Mercadona Ticket Analyzer - Installation Test")
    print("=" * 50)
    
    tests = [
        ("Python Imports", test_imports),
        ("File Structure", test_files),
        ("Database", test_database),
        ("PDF Parser", test_pdf_parser)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"  ❌ {test_name} failed with error: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("📊 Test Results:")
    
    all_passed = True
    for test_name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"  {status} {test_name}")
        if not passed:
            all_passed = False
    
    print("\n" + "=" * 50)
    
    if all_passed:
        print("🎉 All tests passed! The application is ready to run.")
        print("\nNext steps:")
        print("1. Set up Gmail API credentials (see setup instructions)")
        print("2. Run: python run.py")
        print("3. Open: http://localhost:5000")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        print("\nTo fix issues:")
        print("1. Install missing dependencies: pip install -r requirements.txt")
        print("2. Check file structure and permissions")
        print("3. Run this test again")
    
    return all_passed

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

