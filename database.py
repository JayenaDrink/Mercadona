import sqlite3
import json
from datetime import datetime

def json_serial(obj):
    """JSON serializer for objects not serializable by default json code"""
    if isinstance(obj, datetime):
        return obj.isoformat()
    raise TypeError ("Type %s not serializable" % type(obj))
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Database manager for storing and retrieving ticket data"""
    
    def __init__(self, db_path: str = 'mercadona_tickets.db'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create tickets table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email_id TEXT UNIQUE,
                ticket_number TEXT,
                ticket_date DATE,
                total_amount REAL,
                store_info TEXT,
                raw_data TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create items table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_id INTEGER,
                item_name TEXT,
                quantity REAL,
                unit_price REAL,
                total_price REAL,
                FOREIGN KEY (ticket_id) REFERENCES tickets (id)
            )
        ''')
        
        # Create price_history table for tracking price changes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS price_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_name TEXT,
                unit_price REAL,
                date DATE,
                ticket_id INTEGER,
                FOREIGN KEY (ticket_id) REFERENCES tickets (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_ticket(self, ticket_data: Dict) -> int:
        """Save ticket data to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Insert ticket
            cursor.execute('''
                INSERT OR REPLACE INTO tickets 
                (email_id, ticket_number, ticket_date, total_amount, store_info, raw_data)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                ticket_data.get('email_id'),
                ticket_data.get('ticket_number'),
                ticket_data.get('ticket_date'),
                ticket_data.get('total_amount', 0.0),
                json.dumps(ticket_data.get('store_info', {})),
                json.dumps(ticket_data.get('raw_data', {}), default=json_serial)
            ))
            
            ticket_id = cursor.lastrowid
            
            # Insert items
            for item in ticket_data.get('items', []):
                cursor.execute('''
                    INSERT INTO items 
                    (ticket_id, item_name, quantity, unit_price, total_price)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    ticket_id,
                    item['name'],
                    item['quantity'],
                    item['unit_price'],
                    item['total_price']
                ))
                
                # Insert price history
                cursor.execute('''
                    INSERT INTO price_history 
                    (item_name, unit_price, date, ticket_id)
                    VALUES (?, ?, ?, ?)
                ''', (
                    item['name'],
                    item['unit_price'],
                    ticket_data.get('ticket_date'),
                    ticket_id
                ))
            
            conn.commit()
            return ticket_id
            
        except Exception as e:
            logger.error(f"Error saving ticket: {e}")
            conn.rollback()
            return None
        finally:
            conn.close()
    
    def get_monthly_totals(self, year: int = None) -> List[Dict]:
        """Get monthly spending totals"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if year:
            query = '''
                SELECT 
                    strftime('%Y-%m', ticket_date) as month,
                    COUNT(*) as ticket_count,
                    SUM(total_amount) as total_spent
                FROM tickets 
                WHERE strftime('%Y', ticket_date) = ?
                GROUP BY strftime('%Y-%m', ticket_date)
                ORDER BY month
            '''
            cursor.execute(query, (str(year),))
        else:
            query = '''
                SELECT 
                    strftime('%Y-%m', ticket_date) as month,
                    COUNT(*) as ticket_count,
                    SUM(total_amount) as total_spent
                FROM tickets 
                WHERE ticket_date IS NOT NULL
                GROUP BY strftime('%Y-%m', ticket_date)
                ORDER BY month
            '''
            cursor.execute(query)
        
        results = []
        for row in cursor.fetchall():
            results.append({
                'month': row[0],
                'ticket_count': row[1],
                'total_spent': row[2] or 0.0
            })
        
        conn.close()
        return results
    
    def get_item_summary(self) -> List[Dict]:
        """Get item summary with price history"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get all items with their latest price and total quantity purchased
        query = '''
            SELECT 
                i.item_name,
                SUM(i.quantity) as total_quantity,
                SUM(i.total_price) as total_spent,
                COUNT(DISTINCT i.ticket_id) as purchase_count,
                AVG(i.unit_price) as avg_price,
                MIN(i.unit_price) as min_price,
                MAX(i.unit_price) as max_price
            FROM items i
            JOIN tickets t ON i.ticket_id = t.id
            GROUP BY i.item_name
            ORDER BY total_spent DESC
        '''
        
        cursor.execute(query)
        items = []
        
        for row in cursor.fetchall():
            item_name = row[0]
            
            # Get price history for this item
            price_history = self._get_price_history(item_name)
            
            items.append({
                'name': item_name,
                'total_quantity': row[1],
                'total_spent': row[2],
                'purchase_count': row[3],
                'avg_price': row[4],
                'min_price': row[5],
                'max_price': row[6],
                'price_history': price_history
            })
        
        conn.close()
        return items
    
    def _get_price_history(self, item_name: str) -> List[Dict]:
        """Get price history for a specific item"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = '''
            SELECT unit_price, date, ticket_id
            FROM price_history 
            WHERE item_name = ?
            ORDER BY date
        '''
        
        cursor.execute(query, (item_name,))
        
        history = []
        for row in cursor.fetchall():
            history.append({
                'price': row[0],
                'date': row[1],
                'ticket_id': row[2]
            })
        
        conn.close()
        return history
    
    def get_all_tickets(self) -> List[Dict]:
        """Get all tickets with basic information"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = '''
            SELECT id, email_id, ticket_number, ticket_date, total_amount, store_info
            FROM tickets
            ORDER BY ticket_date DESC
        '''
        
        cursor.execute(query)
        
        tickets = []
        for row in cursor.fetchall():
            tickets.append({
                'id': row[0],
                'email_id': row[1],
                'ticket_number': row[2],
                'ticket_date': row[3],
                'total_amount': row[4],
                'store_info': json.loads(row[5]) if row[5] else {}
            })
        
        conn.close()
        return tickets
    
    def get_ticket_items(self, ticket_id: int) -> List[Dict]:
        """Get items for a specific ticket"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = '''
            SELECT item_name, quantity, unit_price, total_price
            FROM items
            WHERE ticket_id = ?
            ORDER BY item_name
        '''
        
        cursor.execute(query, (ticket_id,))
        
        items = []
        for row in cursor.fetchall():
            items.append({
                'name': row[0],
                'quantity': row[1],
                'unit_price': row[2],
                'total_price': row[3]
            })
        
        conn.close()
        return items
    
    def get_statistics(self) -> Dict:
        """Get overall statistics"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total tickets and spending
        cursor.execute('SELECT COUNT(*), SUM(total_amount) FROM tickets')
        total_tickets, total_spent = cursor.fetchone()
        
        # Date range
        cursor.execute('SELECT MIN(ticket_date), MAX(ticket_date) FROM tickets')
        min_date, max_date = cursor.fetchone()
        
        # Average ticket value
        cursor.execute('SELECT AVG(total_amount) FROM tickets')
        avg_ticket_value = cursor.fetchone()[0] or 0
        
        # Most purchased items
        cursor.execute('''
            SELECT item_name, SUM(quantity) as total_qty
            FROM items
            GROUP BY item_name
            ORDER BY total_qty DESC
            LIMIT 5
        ''')
        top_items = cursor.fetchall()
        
        conn.close()
        
        return {
            'total_tickets': total_tickets or 0,
            'total_spent': total_spent or 0.0,
            'avg_ticket_value': avg_ticket_value,
            'date_range': {
                'start': min_date,
                'end': max_date
            },
            'top_items': [{'name': item[0], 'quantity': item[1]} for item in top_items]
        }

