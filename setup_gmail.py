#!/usr/bin/env python3
"""
Gmail API Setup Helper
This script helps you set up Gmail API credentials step by step.
"""

import os
import json
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

def setup_gmail_credentials():
    """Interactive setup for Gmail API credentials"""
    
    print("🔧 Gmail API Setup Helper")
    print("=" * 50)
    print()
    
    # Check if credentials.json exists
    if os.path.exists('credentials.json'):
        print("✅ credentials.json found!")
        print("📋 Testing Gmail API connection...")
        
        try:
            # Test the credentials
            from gmail_client import GmailClient
            client = GmailClient('credentials.json', 'token.json')
            print("✅ Gmail API connection successful!")
            print("🎉 You're ready to fetch Mercadona tickets!")
            return True
        except Exception as e:
            print(f"❌ Error testing credentials: {e}")
            print("🔄 Let's re-authenticate...")
            if os.path.exists('token.json'):
                os.remove('token.json')
    
    # If no credentials or test failed
    print("📝 Gmail API Setup Instructions:")
    print()
    print("1. Go to: https://console.cloud.google.com/")
    print("2. Create a new project (or select existing)")
    print("3. Enable Gmail API:")
    print("   - Go to 'APIs & Services' → 'Library'")
    print("   - Search for 'Gmail API' and enable it")
    print("4. Create OAuth 2.0 credentials:")
    print("   - Go to 'APIs & Services' → 'Credentials'")
    print("   - Click 'Create Credentials' → 'OAuth 2.0 Client IDs'")
    print("   - Choose 'Desktop Application'")
    print("   - Download the JSON file")
    print("5. Rename the downloaded file to 'credentials.json'")
    print("6. Place it in this directory")
    print()
    
    # Wait for user to place credentials.json
    while True:
        response = input("Have you placed credentials.json in this directory? (y/n): ").lower().strip()
        if response == 'y':
            break
        elif response == 'n':
            print("Please follow the steps above and place credentials.json in this directory.")
            continue
        else:
            print("Please answer 'y' or 'n'")
    
    # Test the new credentials
    if os.path.exists('credentials.json'):
        print("\n🔄 Testing new credentials...")
        try:
            from gmail_client import GmailClient
            client = GmailClient('credentials.json', 'token.json')
            print("✅ Gmail API setup successful!")
            print("🎉 You're ready to fetch Mercadona tickets!")
            return True
        except Exception as e:
            print(f"❌ Error: {e}")
            print("Please check your credentials.json file and try again.")
            return False
    else:
        print("❌ credentials.json not found. Please try again.")
        return False

def test_gmail_connection():
    """Test Gmail connection and show sample data"""
    try:
        from gmail_client import GmailClient
        client = GmailClient('credentials.json', 'token.json')
        
        print("\n📧 Testing Gmail connection...")
        
        # Search for Mercadona emails
        query = 'from:mercadona OR from:ticket_digital@mail.mercadona.com'
        messages = client.search_emails(query, max_results=5)
        
        print(f"✅ Found {len(messages)} Mercadona-related emails")
        
        if messages:
            print("\n📋 Recent Mercadona emails:")
            for i, msg in enumerate(messages[:3]):
                email_content = client.get_email_content(msg['id'])
                if email_content:
                    print(f"  {i+1}. {email_content['subject']} ({email_content['date'].strftime('%Y-%m-%d')})")
                    print(f"     Attachments: {len(email_content['attachments'])}")
        
        return True
        
    except Exception as e:
        print(f"❌ Gmail connection failed: {e}")
        return False

if __name__ == '__main__':
    if setup_gmail_credentials():
        test_gmail_connection()

