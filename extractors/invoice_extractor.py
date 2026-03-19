"""
Invoice Information Extractor
"""
import re
from typing import Dict
import logging
from extractors.base_extractor import BaseExtractor

logger = logging.getLogger(__name__)


class InvoiceExtractor(BaseExtractor):
    """
    Extracts information from invoices
    """
    
    def __init__(self):
        super().__init__()
        self.required_fields = ['invoice_number', 'invoice_date', 'total_amount']
    
    def extract(self, text: str) -> Dict:
        """
        Extract invoice information from text
        
        Args:
            text: Extracted text from invoice
            
        Returns:
            Dictionary with extracted invoice fields
        """
        extracted = {
            'invoice_number': self._extract_invoice_number(text),
            'invoice_date': self._extract_invoice_date(text),
            'vendor_name': self._extract_vendor_name(text),
            'customer_name': self._extract_customer_name(text),
            'total_amount': self._extract_total_amount(text),
            'tax_amount': self._extract_tax_amount(text),
            'net_amount': self._extract_net_amount(text),
            'currency': self._extract_currency(text),
            'due_date': self._extract_due_date(text),
            'items': self._extract_line_items(text)
        }
        
        # Calculate confidence
        confidence = self.calculate_confidence(extracted, self.required_fields)
        extracted['extraction_confidence'] = confidence
        
        logger.info(f"Invoice extraction completed with confidence: {confidence:.2f}")
        return extracted
    
    def _extract_invoice_number(self, text: str) -> str:
        """Extract invoice number"""
        labels = [
            'invoice no', 'invoice number', 'invoice#', 'inv no',
            'invoice id', 'bill no', 'bill number'
        ]
        
        invoice_num = self.find_field_value(text, labels)
        
        if not invoice_num:
            # Try pattern matching
            pattern = r'(?:invoice|inv)[\s#:]*([A-Z0-9\-/]+)'
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                invoice_num = match.group(1)
        
        return invoice_num if invoice_num else ""
    
    def _extract_invoice_date(self, text: str) -> str:
        """Extract invoice date"""
        labels = ['invoice date', 'date', 'dated', 'bill date']
        
        date = self.find_field_value(text, labels)
        
        if not date:
            # Get first date found in document
            dates = self.extract_dates(text)
            date = dates[0] if dates else ""
        
        return date
    
    def _extract_vendor_name(self, text: str) -> str:
        """Extract vendor/seller name"""
        # Usually appears at the top of invoice
        lines = text.split('\n')
        
        # Look for "from", "seller", "vendor" keywords
        for i, line in enumerate(lines[:10]):  # Check first 10 lines
            if any(kw in line.lower() for kw in ['from', 'seller', 'vendor']):
                # Next line likely contains name
                if i + 1 < len(lines):
                    return lines[i + 1].strip()
        
        # Fallback: first non-empty line (often company name)
        for line in lines[:5]:
            if line.strip() and len(line.strip()) > 3:
                return line.strip()
        
        return ""
    
    def _extract_customer_name(self, text: str) -> str:
        """Extract customer/buyer name"""
        labels = ['bill to', 'customer', 'buyer', 'client', 'to']
        
        customer = self.find_field_value(text, labels)
        return customer if customer else ""
    
    def _extract_total_amount(self, text: str) -> float:
        """Extract total amount"""
        # Look for total keywords
        total_pattern = r'(?:total|grand total|amount due|balance due)\s*:?\s*(?:Rs\.?\s*|INR\s*|₹\s*)?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)'
        
        match = re.search(total_pattern, text, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1).replace(',', ''))
            except ValueError:
                pass
        
        # Fallback: get largest amount
        amounts = self.extract_amounts(text)
        return max(amounts) if amounts else 0.0
    
    def _extract_tax_amount(self, text: str) -> float:
        """Extract tax amount"""
        tax_pattern = r'(?:tax|gst|vat|cgst|sgst|igst)\s*:?\s*(?:Rs\.?\s*|INR\s*|₹\s*)?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)'
        
        matches = re.findall(tax_pattern, text, re.IGNORECASE)
        total_tax = 0.0
        
        for match in matches:
            try:
                total_tax += float(match.replace(',', ''))
            except ValueError:
                continue
        
        return total_tax
    
    def _extract_net_amount(self, text: str) -> float:
        """Extract net/subtotal amount"""
        net_pattern = r'(?:subtotal|sub total|net amount|taxable amount)\s*:?\s*(?:Rs\.?\s*|INR\s*|₹\s*)?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)'
        
        match = re.search(net_pattern, text, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1).replace(',', ''))
            except ValueError:
                pass
        
        return 0.0
    
    def _extract_currency(self, text: str) -> str:
        """Extract currency"""
        if '₹' in text or 'rs' in text.lower() or 'inr' in text.lower():
            return 'INR'
        elif '$' in text or 'usd' in text.lower():
            return 'USD'
        elif '€' in text or 'eur' in text.lower():
            return 'EUR'
        return 'INR'  # Default
    
    def _extract_due_date(self, text: str) -> str:
        """Extract due date"""
        labels = ['due date', 'payment due', 'due by']
        
        due_date = self.find_field_value(text, labels)
        return due_date if due_date else ""
    
    def _extract_line_items(self, text: str) -> list:
        """
        Extract line items from invoice
        Returns list of items with description and amount
        """
        items = []
        
        # This is a simplified version
        # In production, you'd use more sophisticated table detection
        lines = text.split('\n')
        
        for line in lines:
            # Look for lines with amounts
            amounts = re.findall(self.amount_pattern, line)
            if amounts and len(line.strip()) > 10:
                items.append({
                    'description': line.strip(),
                    'amount': amounts[-1]  # Last amount is usually total
                })
        
        return items[:20]  # Limit to 20 items
