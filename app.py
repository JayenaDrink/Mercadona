from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import os
from datetime import datetime, timedelta
import logging
from config import Config
from gmail_client import GmailClient
from pdf_parser import MercadonaTicketParser
from database import DatabaseManager

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config.from_object(Config)

# Initialize components
db = DatabaseManager()
pdf_parser = MercadonaTicketParser()

# Initialize Gmail client (will be created when needed)
gmail_client = None

def get_gmail_client():
    """Get or create Gmail client"""
    global gmail_client
    if gmail_client is None:
        try:
            gmail_client = GmailClient(
                app.config['GMAIL_CREDENTIALS_FILE'],
                app.config['GMAIL_TOKEN_FILE']
            )
        except Exception as e:
            logger.error(f"Failed to initialize Gmail client: {e}")
            return None
    return gmail_client

@app.route('/')
def index():
    """Main dashboard page"""
    stats = db.get_statistics()
    monthly_totals = db.get_monthly_totals()
    
    return render_template('index.html', 
                         stats=stats, 
                         monthly_totals=monthly_totals)

@app.route('/fetch_emails')
def fetch_emails():
    """Fetch and process new emails from Gmail"""
    try:
        client = get_gmail_client()
        if not client:
            flash('Gmail client not configured. Please check your credentials.', 'error')
            return redirect(url_for('index'))
        
        # Get emails from last 365 days (1 year)
        tickets = client.get_mercadona_tickets(days_back=365)
        
        processed_count = 0
        for ticket in tickets:
            # Process each attachment (PDF)
            for attachment in ticket['attachments']:
                if attachment['filename'].lower().endswith('.pdf'):
                    # Download PDF
                    pdf_data = client.download_attachment(
                        ticket['id'], 
                        attachment['attachment_id']
                    )
                    
                    if pdf_data:
                        # Parse PDF
                        parsed_data = pdf_parser.parse_pdf(pdf_data)
                        
                        # Save to database
                        ticket_data = {
                            'email_id': ticket['id'],
                            'ticket_number': parsed_data.get('ticket_number'),
                            'ticket_date': parsed_data.get('ticket_date'),
                            'total_amount': parsed_data.get('total_amount', 0.0),
                            'store_info': parsed_data.get('store_info', {}),
                            'items': parsed_data.get('items', []),
                            'raw_data': parsed_data
                        }
                        
                        db.save_ticket(ticket_data)
                        processed_count += 1
        
        flash(f'Successfully processed {processed_count} tickets from {len(tickets)} emails.', 'success')
        
    except Exception as e:
        logger.error(f"Error fetching emails: {e}")
        flash(f'Error fetching emails: {str(e)}', 'error')
    
    return redirect(url_for('index'))

@app.route('/monthly')
def monthly_report():
    """Monthly spending report"""
    year = request.args.get('year', datetime.now().year, type=int)
    monthly_totals = db.get_monthly_totals(year)
    
    return render_template('monthly.html', 
                         monthly_totals=monthly_totals, 
                         year=year)

@app.route('/items')
def items_report():
    """Items summary report"""
    items = db.get_item_summary()
    
    return render_template('items.html', items=items)

@app.route('/tickets')
def tickets_list():
    """List all tickets"""
    tickets = db.get_all_tickets()
    
    return render_template('tickets.html', tickets=tickets)

@app.route('/ticket/<int:ticket_id>')
def ticket_detail(ticket_id):
    """View ticket details"""
    tickets = db.get_all_tickets()
    ticket = next((t for t in tickets if t['id'] == ticket_id), None)
    
    if not ticket:
        flash('Ticket not found', 'error')
        return redirect(url_for('tickets_list'))
    
    ticket_items = db.get_ticket_items(ticket_id)
    ticket['items'] = ticket_items
    
    return render_template('ticket_detail.html', ticket=ticket)

@app.route('/api/monthly_totals')
def api_monthly_totals():
    """API endpoint for monthly totals (for charts)"""
    year = request.args.get('year', datetime.now().year, type=int)
    monthly_totals = db.get_monthly_totals(year)
    
    return jsonify(monthly_totals)

@app.route('/api/item_prices/<item_name>')
def api_item_prices(item_name):
    """API endpoint for item price history"""
    items = db.get_item_summary()
    item = next((i for i in items if i['name'] == item_name), None)
    
    if not item:
        return jsonify({'error': 'Item not found'}), 404
    
    return jsonify(item['price_history'])

@app.route('/setup')
def setup():
    """Setup page with instructions"""
    return render_template('setup.html')

@app.route('/price_history')
def price_history():
    """Price history page"""
    return render_template('price_history.html')

@app.route('/ticket_simple')
def ticket_simple():
    """Simple ticket detail page"""
    return render_template('ticket_simple.html')

@app.route('/api/ticket/<int:ticket_id>')
def api_ticket_detail(ticket_id):
    """API endpoint for ticket details"""
    tickets = db.get_all_tickets()
    ticket = next((t for t in tickets if t['id'] == ticket_id), None)
    
    if not ticket:
        return jsonify({'error': 'Ticket not found'}), 404
    
    ticket_items = db.get_ticket_items(ticket_id)
    
    return jsonify({
        'id': ticket['id'],
        'ticket_date': ticket['ticket_date'],
        'ticket_number': ticket['ticket_number'],
        'total_amount': ticket['total_amount'],
        'store_info': ticket['store_info'],
        'items': ticket_items
    })

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('uploads', exist_ok=True)
    os.makedirs('reports', exist_ok=True)
    
    app.run(debug=app.config['DEBUG'], host='0.0.0.0', port=5001)

