#!/usr/bin/env python3
"""
Mercadona Ticket Analyzer
Run this script to start the application
"""

import os
import sys
from app import app

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('reports', exist_ok=True)
    
    # Check if credentials file exists
    if not os.path.exists('credentials.json'):
        print("⚠️  Warning: credentials.json not found!")
        print("Please follow the setup instructions to configure Gmail API credentials.")
        print("You can still run the app, but Gmail features won't work.")
        print()
    
    print("🚀 Starting Mercadona Ticket Analyzer...")
    print("📧 Gmail integration: " + ("✅ Ready" if os.path.exists('credentials.json') else "❌ Not configured"))
    print("🌐 Web interface: http://localhost:5001")
    print("📊 Dashboard: http://localhost:5001")
    print()
    print("Press Ctrl+C to stop the server")
    print("-" * 50)
    
    try:
        app.run(debug=True, host='0.0.0.0', port=5001)
    except KeyboardInterrupt:
        print("\n👋 Goodbye!")
        sys.exit(0)

