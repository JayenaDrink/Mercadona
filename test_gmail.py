#!/usr/bin/env python3
"""
Test Gmail API connection and fetch sample Mercadona tickets
"""

import os
from gmail_client import GmailClient

def test_gmail_connection():
    """Test Gmail connection and show available tickets"""
    
    print("📧 Testing Gmail API Connection...")
    print("=" * 50)
    
    try:
        # Initialize Gmail client
        client = GmailClient('credentials.json', 'token.json')
        print("✅ Gmail client initialized successfully!")
        
        # Search for Mercadona emails
        print("\n🔍 Searching for Mercadona emails...")
        query = 'from:mercadona OR from:ticket_digital@mail.mercadona.com OR subject:(ticket factura compra)'
        messages = client.search_emails(query, max_results=10)
        
        print(f"📊 Found {len(messages)} Mercadona-related emails")
        
        if messages:
            print("\n📋 Recent Mercadona emails:")
            tickets_with_attachments = 0
            
            for i, msg in enumerate(messages[:5]):  # Show first 5
                email_content = client.get_email_content(msg['id'])
                if email_content:
                    attachment_count = len(email_content['attachments'])
                    if attachment_count > 0:
                        tickets_with_attachments += 1
                    
                    print(f"  {i+1}. 📧 {email_content['subject'][:60]}...")
                    print(f"     📅 Date: {email_content['date'].strftime('%Y-%m-%d %H:%M')}")
                    print(f"     📎 Attachments: {attachment_count} PDF(s)")
                    print()
            
            print(f"🎫 Total emails with PDF attachments: {tickets_with_attachments}")
            
            if tickets_with_attachments > 0:
                print("\n✅ Ready to process tickets!")
                print("🚀 You can now use the 'Fetch New Tickets' feature in the web app")
            else:
                print("\n⚠️  No emails with PDF attachments found")
                print("📝 Make sure you have Mercadona digital tickets in your Gmail")
        
        else:
            print("\n⚠️  No Mercadona emails found in your Gmail")
            print("📝 Check if you have emails from:")
            print("   - ticket_digital@mail.mercadona.com")
            print("   - Any Mercadona email with 'ticket', 'factura', or 'compra' in subject")
        
        return True
        
    except Exception as e:
        print(f"❌ Gmail connection failed: {e}")
        print("\n🔧 Troubleshooting:")
        print("1. Make sure credentials.json is valid")
        print("2. Check your internet connection")
        print("3. Verify Gmail API is enabled in Google Cloud Console")
        return False

if __name__ == '__main__':
    test_gmail_connection()


