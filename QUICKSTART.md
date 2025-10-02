# 🚀 Quick Start Guide - Mercadona Ticket Analyzer

## What This App Does

This application analyzes your digital Mercadona tickets by:
- 📧 Fetching emails from your Gmail account (`ticket_digital@mail.mercadona.com`)
- 📄 Extracting data from PDF attachments
- 📊 Providing detailed analytics and reports
- 💰 Tracking spending patterns and price changes

## 🎯 Key Features

1. **Monthly Reports**: Total spending per month
2. **Item Analysis**: Track what you buy most often
3. **Price History**: Monitor price changes over time
4. **Beautiful Dashboard**: Modern web interface with charts

## ⚡ Quick Installation

### Option 1: Automated Installation
```bash
# Run the installation script
./install.sh
```

### Option 2: Manual Installation
```bash
# Install Python dependencies
pip3 install -r requirements.txt

# Test the installation
python3 test_installation.py
```

## 🎭 Demo Mode (No Gmail Setup Required)

If you want to see how the app works without setting up Gmail:

```bash
# Create sample data
python3 demo.py

# Run the app
python3 run.py

# Open browser: http://localhost:5000
```

## 📧 Gmail Setup (For Real Data)

1. **Go to Google Cloud Console**: https://console.cloud.google.com/
2. **Create a project** or select existing one
3. **Enable Gmail API**:
   - Go to "APIs & Services" > "Library"
   - Search for "Gmail API" and enable it
4. **Create credentials**:
   - Go to "APIs & Services" > "Credentials"
   - Click "Create Credentials" > "OAuth 2.0 Client IDs"
   - Choose "Desktop Application"
   - Download the JSON file
   - Rename it to `credentials.json`
   - Place it in the project directory
5. **Run the app** and click "Fetch New Tickets"

## 🚀 Running the Application

```bash
# Start the web server
python3 run.py

# Open your browser
open http://localhost:5000
```

## 📊 Using the App

1. **Dashboard**: Overview of your spending
2. **Monthly Report**: Detailed monthly breakdown
3. **Items Summary**: Track individual items and price changes
4. **All Tickets**: Browse all processed tickets
5. **Setup**: Gmail configuration instructions

## 🔧 Troubleshooting

### No Tickets Found
- Check that you have Mercadona emails in Gmail
- Look for emails with "ticket", "factura", or "compra" in subject
- Ensure emails have PDF attachments

### Gmail API Issues
- Verify `credentials.json` is in the project directory
- Check that Gmail API is enabled in Google Cloud Console
- Delete `token.json` and re-authenticate if needed

### PDF Parsing Issues
- Some PDFs may be images rather than text
- Check console logs for parsing errors
- The app works best with text-based PDFs

## 📁 Project Structure

```
Mercadona/
├── app.py                 # Main Flask application
├── config.py             # Configuration
├── gmail_client.py       # Gmail API integration
├── pdf_parser.py         # PDF parsing
├── database.py           # Database operations
├── run.py               # Easy startup script
├── demo.py              # Demo mode
├── test_installation.py # Installation test
├── install.sh           # Installation script
├── requirements.txt     # Python dependencies
├── templates/           # Web interface
└── README.md           # Detailed documentation
```

## 🎉 Success!

Once everything is working, you'll have:
- ✅ Automatic ticket processing from Gmail
- ✅ Beautiful web dashboard
- ✅ Monthly spending reports
- ✅ Item analysis and price tracking
- ✅ Detailed ticket views

## 💡 Tips

- The app processes tickets from the last 30 days by default
- You can modify the search period in the code
- PDF parsing works best with standard Mercadona ticket formats
- All data is stored locally in SQLite database

## 🆘 Need Help?

1. Check the troubleshooting section above
2. Run `python3 test_installation.py` to diagnose issues
3. Check the console logs for error messages
4. Review the setup instructions in the web interface

---

**Happy analyzing! 🛒📊**
