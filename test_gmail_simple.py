#!/usr/bin/env python3
"""
Simple Gmail test after OAuth consent screen is configured
"""

import os
from gmail_client import GmailClient

def test_gmail_simple():
    """Simple Gmail connection test"""
    
    print("📧 Testing Gmail Connection (After OAuth Setup)...")
    print("=" * 55)
    
    try:
        # Remove old token if it exists
        if os.path.exists('token.json'):
            os.remove('token.json')
            print("🗑️  Removed old token - will re-authenticate")
        
        # Initialize Gmail client (this will open browser for auth)
        print("🔐 Initializing Gmail client...")
        print("📱 A browser window will open for authentication")
        print("⚠️  If you see 'unverified app' warning, click 'Advanced' → 'Go to [App Name] (unsafe)'")
        
        client = GmailClient('credentials.json', 'token.json')
        print("✅ Gmail client initialized successfully!")
        
        # Test basic connection
        print("\n🔍 Testing basic Gmail connection...")
        messages = client.search_emails('from:mercadona', max_results=1)
        print(f"✅ Connection successful! Found {len(messages)} Mercadona emails")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("\n🔧 If you still get access_denied error:")
        print("1. Make sure OAuth consent screen is configured")
        print("2. Add your email to test users")
        print("3. Try again in a few minutes (changes can take time)")
        return False

if __name__ == '__main__':
    test_gmail_simple()


