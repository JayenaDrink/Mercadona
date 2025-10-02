#!/usr/bin/env python3
"""
Demo script for Mercadona Ticket Analyzer
This script creates sample data to demonstrate the application features
"""

import os
import sys
from datetime import datetime, timedelta
import random

# Add current directory to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import DatabaseManager
from pdf_parser import MercadonaTicketParser

def create_sample_data():
    """Create sample ticket data for demonstration"""
    print("🎭 Creating sample data for demonstration...")
    
    db = DatabaseManager('demo_mercadona_tickets.db')
    
    # Sample items that might appear in Mercadona tickets
    sample_items = [
        "Leche entera Hacendado 1L",
        "Pan de molde integral",
        "Huevos frescos (12 unidades)",
        "Aceite de oliva virgen extra",
        "Tomates pera (kg)",
        "Cebollas (kg)",
        "Pollo entero fresco",
        "Yogur natural (4 unidades)",
        "Queso manchego semicurado",
        "Jamón serrano lonchas",
        "Atún en aceite de oliva",
        "Arroz bomba (1kg)",
        "Pasta espaguetis (500g)",
        "Salsa de tomate",
        "Ajo (3 cabezas)",
        "Patatas (2kg)",
        "Plátanos (kg)",
        "Manzanas golden (kg)",
        "Naranjas (kg)",
        "Café molido",
        "Azúcar blanco (1kg)",
        "Sal marina",
        "Vinagre de vino",
        "Detergente líquido",
        "Papel higiénico (4 rollos)",
        "Champú y acondicionador",
        "Pasta de dientes",
        "Cepillo de dientes",
        "Desodorante",
        "Crema hidratante"
    ]
    
    # Generate sample tickets for the last 6 months
    start_date = datetime.now() - timedelta(days=180)
    
    for month_offset in range(6):
        # Generate 3-8 tickets per month
        num_tickets = random.randint(3, 8)
        
        for ticket_num in range(num_tickets):
            # Random date in the month
            days_in_month = 30
            random_day = random.randint(1, days_in_month)
            ticket_date = start_date + timedelta(days=month_offset * 30 + random_day)
            
            # Generate ticket data
            ticket_data = {
                'email_id': f'demo_email_{month_offset}_{ticket_num}',
                'ticket_number': f'DEMO{random.randint(100000, 999999)}',
                'ticket_date': ticket_date,
                'total_amount': 0.0,
                'store_info': {
                    'name': 'Mercadona S.A.',
                    'address': f'Calle Demo {random.randint(1, 100)}, Madrid',
                    'postal_code': f'{random.randint(10000, 99999)}'
                },
                'items': [],
                'raw_data': {}
            }
            
            # Generate 5-15 items per ticket
            num_items = random.randint(5, 15)
            selected_items = random.sample(sample_items, num_items)
            
            for item_name in selected_items:
                quantity = round(random.uniform(0.5, 3.0), 2)
                unit_price = round(random.uniform(0.50, 15.00), 2)
                total_price = round(quantity * unit_price, 2)
                
                ticket_data['items'].append({
                    'name': item_name,
                    'quantity': quantity,
                    'unit_price': unit_price,
                    'total_price': total_price
                })
                
                ticket_data['total_amount'] += total_price
            
            ticket_data['total_amount'] = round(ticket_data['total_amount'], 2)
            
            # Save ticket to database
            db.save_ticket(ticket_data)
    
    print(f"✅ Created sample data with tickets from {start_date.strftime('%Y-%m-%d')} to {datetime.now().strftime('%Y-%m-%d')}")
    return db

def show_sample_statistics(db):
    """Show sample statistics"""
    print("\n📊 Sample Statistics:")
    print("=" * 40)
    
    stats = db.get_statistics()
    print(f"Total Tickets: {stats['total_tickets']}")
    print(f"Total Spent: €{stats['total_spent']:.2f}")
    print(f"Average Ticket Value: €{stats['avg_ticket_value']:.2f}")
    
    if stats['date_range']['start']:
        print(f"Date Range: {stats['date_range']['start']} to {stats['date_range']['end']}")
    
    print(f"\nTop Items:")
    for item in stats['top_items'][:5]:
        print(f"  - {item['name']}: {item['quantity']} units")
    
    monthly_totals = db.get_monthly_totals()
    print(f"\nMonthly Breakdown:")
    for month in monthly_totals[-3:]:  # Show last 3 months
        print(f"  - {month['month']}: {month['ticket_count']} tickets, €{month['total_spent']:.2f}")

def main():
    """Main demo function"""
    print("🎭 Mercadona Ticket Analyzer - Demo Mode")
    print("=" * 50)
    print("This demo creates sample data to show how the application works.")
    print("You can then run the web interface to explore the features.")
    print()
    
    try:
        # Create sample data
        db = create_sample_data()
        
        # Show statistics
        show_sample_statistics(db)
        
        print("\n" + "=" * 50)
        print("🎉 Demo data created successfully!")
        print()
        print("Next steps:")
        print("1. Run the web application: python3 run.py")
        print("2. Open your browser: http://localhost:5000")
        print("3. Explore the dashboard, monthly reports, and item analysis")
        print()
        print("Note: This demo uses sample data. To use real data:")
        print("- Set up Gmail API credentials (see setup instructions)")
        print("- Use the 'Fetch New Tickets' feature in the web interface")
        
    except Exception as e:
        print(f"❌ Error creating demo data: {e}")
        return False
    
    return True

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

