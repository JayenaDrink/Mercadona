import re
import PyPDF2
import io
from datetime import datetime
from typing import List, Dict, Optional
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MercadonaTicketParser:
    """Parser for Mercadona digital tickets (PDFs)"""
    
    def __init__(self):
        self.items = []
        self.total_amount = 0.0
        self.ticket_date = None
        self.ticket_number = None
        self.store_info = {}
    
    def parse_pdf(self, pdf_data: bytes) -> Dict:
        """Parse PDF data and extract ticket information"""
        try:
            pdf_file = io.BytesIO(pdf_data)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            # Extract text from all pages
            full_text = ""
            for page in pdf_reader.pages:
                full_text += page.extract_text() + "\n"
            
            return self._parse_text(full_text)
            
        except Exception as e:
            logger.error(f"Error parsing PDF: {e}")
            return self._create_empty_result()
    
    def _parse_text(self, text: str) -> Dict:
        """Parse the extracted text to find ticket information"""
        lines = text.split('\n')
        
        # Find ticket date
        self.ticket_date = self._extract_date(lines)
        
        # Find ticket number
        self.ticket_number = self._extract_ticket_number(lines)
        
        # Find store information
        self.store_info = self._extract_store_info(lines)
        
        # Find items and prices
        self.items = self._extract_items(lines)
        
        # Find total amount
        self.total_amount = self._extract_total_amount(lines)
        
        return {
            'ticket_date': self.ticket_date,
            'ticket_number': self.ticket_number,
            'store_info': self.store_info,
            'items': self.items,
            'total_amount': self.total_amount,
            'raw_text': text
        }
    
    def _extract_date(self, lines: List[str]) -> Optional[datetime]:
        """Extract ticket date from text"""
        date_patterns = [
            r'(\d{1,2})[\/\-](\d{1,2})[\/\-](\d{4})',  # DD/MM/YYYY or DD-MM-YYYY
            r'(\d{4})[\/\-](\d{1,2})[\/\-](\d{1,2})',  # YYYY/MM/DD or YYYY-MM-DD
            r'(\d{1,2})\s+de\s+(\w+)\s+de\s+(\d{4})',  # DD de MMM de YYYY (Spanish)
        ]
        
        for line in lines:
            for pattern in date_patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    try:
                        if 'de' in pattern:  # Spanish format
                            day, month_name, year = match.groups()
                            month_map = {
                                'enero': 1, 'febrero': 2, 'marzo': 3, 'abril': 4,
                                'mayo': 5, 'junio': 6, 'julio': 7, 'agosto': 8,
                                'septiembre': 9, 'octubre': 10, 'noviembre': 11, 'diciembre': 12
                            }
                            month = month_map.get(month_name.lower(), 1)
                            return datetime(int(year), month, int(day))
                        else:
                            groups = match.groups()
                            if len(groups[0]) == 4:  # YYYY/MM/DD
                                year, month, day = groups
                            else:  # DD/MM/YYYY
                                day, month, year = groups
                            return datetime(int(year), int(month), int(day))
                    except ValueError:
                        continue
        
        return None
    
    def _extract_ticket_number(self, lines: List[str]) -> Optional[str]:
        """Extract ticket number from text"""
        patterns = [
            r'ticket[:\s]*(\d+)',
            r'factura[:\s]*(\d+)',
            r'n[ºo°][:\s]*(\d+)',
            r'numero[:\s]*(\d+)',
        ]
        
        for line in lines:
            for pattern in patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    return match.group(1)
        
        return None
    
    def _extract_store_info(self, lines: List[str]) -> Dict:
        """Extract store information"""
        store_info = {}
        
        for line in lines:
            if 'mercadona' in line.lower():
                store_info['name'] = line.strip()
            elif re.search(r'c\/|calle|avenida|av\.', line, re.IGNORECASE):
                store_info['address'] = line.strip()
            elif re.search(r'cp[:\s]*\d+|código postal[:\s]*\d+', line, re.IGNORECASE):
                store_info['postal_code'] = line.strip()
        
        return store_info
    
    def _extract_items(self, lines: List[str]) -> List[Dict]:
        """Extract items and their prices from the ticket"""
        items = []
        
        # Items to exclude from the list
        exclude_items = [
            'TOTAL (€)', 'TARJETA BANCARIA', 'Importe:', 'Importe:', 'TOTAL', 
            '10%', '4%', '21%', 'IVA', 'SUBTOTAL', 'DESCUENTO',
            'EFECTIVO', 'CAMBIO', 'GRACIAS', 'MERCADONA'
        ]
        
        # Look for item patterns - this is the most complex part
        # Mercadona tickets typically have: item_name quantity x price = total
        item_pattern = r'^(.+?)\s+(\d+(?:,\d+)?)\s+x\s+(\d+,\d{2})\s+=\s+(\d+,\d{2})$'
        
        for line in lines:
            line = line.strip()
            match = re.match(item_pattern, line)
            if match:
                item_name, quantity, unit_price, total_price = match.groups()
                
                # Clean up item name
                item_name = item_name.strip()
                
                # Skip unwanted items - more robust filtering
                item_upper = item_name.upper().strip()
                if (any(exclude_item in item_upper for exclude_item in exclude_items) or
                    item_upper.startswith('TOTAL') or 
                    item_upper.startswith('IMPORTE') or
                    item_upper.startswith('TARJETA') or
                    len(item_upper) < 3 or
                    item_upper in ['10%', '4%', '21%', 'IVA', '€']):
                    continue
                
                # Convert prices to float
                try:
                    unit_price = float(unit_price.replace(',', '.'))
                    total_price = float(total_price.replace(',', '.'))
                    quantity = float(quantity.replace(',', '.'))
                except ValueError:
                    continue
                
                items.append({
                    'name': item_name,
                    'quantity': quantity,
                    'unit_price': unit_price,
                    'total_price': total_price
                })
        
        # If the above pattern doesn't work, try a simpler approach
        if not items:
            items = self._extract_items_simple(lines)
        
        return items
    
    def _extract_items_simple(self, lines: List[str]) -> List[Dict]:
        """Simpler item extraction method"""
        items = []
        current_item = None
        
        # Items to exclude from the list
        exclude_items = [
            'TOTAL (€)', 'TARJETA BANCARIA', 'Importe:', 'Importe:', 'TOTAL', 
            '10%', '4%', '21%', 'IVA', 'SUBTOTAL', 'DESCUENTO',
            'EFECTIVO', 'CAMBIO', 'GRACIAS', 'MERCADONA'
        ]
        
        for line in lines:
            line = line.strip()
            
            # Look for price patterns
            price_match = re.search(r'(\d+,\d{2})', line)
            if price_match:
                price = float(price_match.group(1).replace(',', '.'))
                
                # If line contains a price and looks like an item
                if len(line) > 5 and not re.match(r'^\d+,\d{2}$', line):
                    # Extract item name (everything before the price)
                    item_name = line[:price_match.start()].strip()
                    
                    # Skip unwanted items - more robust filtering
                    item_upper = item_name.upper().strip()
                    if (item_name and 
                        not any(exclude_item in item_upper for exclude_item in exclude_items) and
                        not item_upper.startswith('TOTAL') and
                        not item_upper.startswith('IMPORTE') and
                        not item_upper.startswith('TARJETA') and
                        len(item_upper) >= 3 and
                        item_upper not in ['10%', '4%', '21%', 'IVA', '€']):
                        items.append({
                            'name': item_name,
                            'quantity': 1.0,
                            'unit_price': price,
                            'total_price': price
                        })
        
        return items
    
    def _extract_total_amount(self, lines: List[str]) -> float:
        """Extract total amount from ticket"""
        patterns = [
            r'total[:\s]*(\d+,\d{2})',
            r'importe total[:\s]*(\d+,\d{2})',
            r'€\s*(\d+,\d{2})',
            r'(\d+,\d{2})\s*€',
        ]
        
        for line in lines:
            for pattern in patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    try:
                        return float(match.group(1).replace(',', '.'))
                    except ValueError:
                        continue
        
        return 0.0
    
    def _create_empty_result(self) -> Dict:
        """Create empty result when parsing fails"""
        return {
            'ticket_date': None,
            'ticket_number': None,
            'store_info': {},
            'items': [],
            'total_amount': 0.0,
            'raw_text': ''
        }

