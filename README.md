# Mercadona Ticket Analyzer

A Python Flask application that analyzes your digital Mercadona tickets by fetching them from Gmail, extracting data from PDFs, and providing comprehensive spending analytics.

## Features

- **Gmail Integration**: Automatically fetches digital tickets from your Gmail account
- **PDF Processing**: Extracts item details, prices, and ticket information from PDF attachments
- **Monthly Reports**: Track your spending patterns by month
- **Item Analysis**: See what you buy most often and track price changes over time
- **Price History**: Monitor how prices change for individual items
- **Web Dashboard**: Beautiful, responsive web interface for viewing all data

## Quick Start

### Prerequisites

- Python 3.7+
- Gmail account with digital tickets
- Google Cloud Project with Gmail API enabled

### Installation

1. Clone or download this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Set up Gmail API credentials:
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select existing one
   - Enable Gmail API
   - Create OAuth 2.0 credentials (Desktop Application)
   - Download the JSON file and rename it to `credentials.json`
   - Place it in the project root directory

4. Run the application:
   ```bash
   python app.py
   ```

5. Open your browser and go to `http://localhost:5000`

## Configuration

The application uses environment variables for configuration. You can create a `.env` file with:

```env
GMAIL_CREDENTIALS_FILE=credentials.json
GMAIL_TOKEN_FILE=token.json
GMAIL_EMAIL=ticket_digital@mail.mercadona.com
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here
DATABASE_URL=sqlite:///mercadona_tickets.db
```

## Usage

1. **Setup**: Follow the setup instructions in the web interface
2. **Fetch Tickets**: Click "Fetch New Tickets" to download and process emails
3. **View Reports**: 
   - Dashboard: Overview of your spending
   - Monthly Report: Detailed monthly breakdown
   - Items Summary: Track individual items and price changes
   - All Tickets: Browse all processed tickets

## Data Structure

The application stores data in a SQLite database with the following tables:

- `tickets`: Basic ticket information (date, amount, store)
- `items`: Individual items from each ticket
- `price_history`: Price changes over time for each item

## PDF Parsing

The application includes a sophisticated PDF parser specifically designed for Mercadona tickets. It extracts:

- Ticket date and number
- Store information
- Item details (name, quantity, unit price, total price)
- Total amount

## Troubleshooting

### Gmail API Issues
- Ensure `credentials.json` is in the project root
- Check that Gmail API is enabled in Google Cloud Console
- Verify OAuth consent screen is configured
- Delete `token.json` and re-authenticate if needed

### No Tickets Found
- Check that you have Mercadona emails in your Gmail
- Look for emails with "ticket", "factura", or "compra" in subject
- Ensure emails have PDF attachments
- Try increasing the search period in the code

### PDF Parsing Issues
- Some PDFs may be images rather than text
- Check console logs for parsing errors
- Consider updating parsing patterns for different ticket formats

## Development

### Project Structure
```
Mercadona/
├── app.py                 # Main Flask application
├── config.py             # Configuration settings
├── gmail_client.py       # Gmail API integration
├── pdf_parser.py         # PDF parsing logic
├── database.py           # Database operations
├── requirements.txt      # Python dependencies
├── templates/            # HTML templates
├── static/              # CSS/JS files
└── README.md            # This file
```

### Adding New Features

The application is designed to be easily extensible:

1. **New KPI Metrics**: Add new database queries in `database.py`
2. **Additional Reports**: Create new routes in `app.py` and templates
3. **Enhanced PDF Parsing**: Update patterns in `pdf_parser.py`
4. **Email Filters**: Modify search queries in `gmail_client.py`

## License

This project is open source and available under the MIT License.

## Contributing

Contributions are welcome! Please feel free to submit issues and pull requests.

## Support

If you encounter any issues or have questions, please check the troubleshooting section or create an issue in the repository.

