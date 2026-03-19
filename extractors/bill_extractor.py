"""
Bill Information Extractor
"""
import re
from typing import Dict
import logging
from extractors.base_extractor import BaseExtractor

logger = logging.getLogger(__name__)


class BillExtractor(BaseExtractor):
    """
    Extracts information from bills (utility bills, phone bills, etc.)
    """
    
    def __init__(self):
        super().__init__()
        self.required_fields = ['bill_number', 'bill_date', 'total_amount']
    
    def extract(self, text: str) -> Dict:
        """
        Extract bill information from text
        
        Args:
            text: Extracted text from bill
            
        Returns:
            Dictionary with extracted bill fields
        """
        extracted = {
            'bill_number': self._extract_bill_number(text),
            'bill_date': self._extract_bill_date(text),
            'biller_name': self._extract_biller_name(text),
            'customer_name': self._extract_customer_name(text),
            'customer_id': self._extract_customer_id(text),
            'total_amount': self._extract_total_amount(text),
            'due_date': self._extract_due_date(text),
            'bill_type': self._extract_bill_type(text),
            'billing_period': self._extract_billing_period(text)
        }
        
        # Calculate confidence
        confidence = self.calculate_confidence(extracted, self.required_fields)
        extracted['extraction_confidence'] = confidence
        
        logger.info(f"Bill extraction completed with confidence: {confidence:.2f}")
        return extracted
    
    def _extract_bill_number(self, text: str) -> str:
        """Extract bill number"""
        labels = [
            'bill no', 'bill number', 'bill#', 'account no',
            'reference no', 'bill id'
        ]
        
        bill_num = self.find_field_value(text, labels)
        
        if not bill_num:
            # Try pattern matching
            pattern = r'(?:bill|account)[\s#:]*([A-Z0-9\-/]+)'
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                bill_num = match.group(1)
        
        return bill_num if bill_num else ""
    
    def _extract_bill_date(self, text: str) -> str:
        """Extract bill date"""
        labels = ['bill date', 'date', 'dated', 'billing date']
        
        date = self.find_field_value(text, labels)
        
        if not date:
            dates = self.extract_dates(text)
            date = dates[0] if dates else ""
        
        return date
    
    def _extract_biller_name(self, text: str) -> str:
        """Extract biller/service provider name"""
        # Common utility providers
        utilities = [
            'electricity', 'water', 'gas', 'telecom', 'phone',
            'internet', 'broadband', 'power', 'energy'
        ]
        
        lines = text.split('\n')
        
        # Look for utility keywords in first few lines
        for line in lines[:10]:
            if any(util in line.lower() for util in utilities):
                return line.strip()
        
        # Fallback: first substantial line
        for line in lines[:5]:
            if line.strip() and len(line.strip()) > 5:
                return line.strip()
        
        return ""
    
    def _extract_customer_name(self, text: str) -> str:
        """Extract customer name"""
        labels = ['customer name', 'name', 'consumer name', 'account holder']
        
        name = self.find_field_value(text, labels)
        return name if name else ""
    
    def _extract_customer_id(self, text: str) -> str:
        """Extract customer/consumer ID"""
        labels = [
            'customer id', 'consumer id', 'consumer no',
            'account number', 'customer number'
        ]
        
        customer_id = self.find_field_value(text, labels)
        return customer_id if customer_id else ""
    
    def _extract_total_amount(self, text: str) -> float:
        """Extract total bill amount"""
        total_pattern = r'(?:total|amount due|total due|bill amount|payable)\s*:?\s*(?:Rs\.?\s*|INR\s*|₹\s*)?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)'
        
        match = re.search(total_pattern, text, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1).replace(',', ''))
            except ValueError:
                pass
        
        # Fallback: get largest amount
        amounts = self.extract_amounts(text)
        return max(amounts) if amounts else 0.0
    
    def _extract_due_date(self, text: str) -> str:
        """Extract payment due date"""
        labels = ['due date', 'payment due', 'pay by', 'last date']
        
        due_date = self.find_field_value(text, labels)
        return due_date if due_date else ""
    
    def _extract_bill_type(self, text: str) -> str:
        """Determine type of bill"""
        text_lower = text.lower()
        
        if any(kw in text_lower for kw in ['electricity', 'power', 'energy']):
            return 'Electricity Bill'
        elif any(kw in text_lower for kw in ['water', 'municipal']):
            return 'Water Bill'
        elif any(kw in text_lower for kw in ['gas', 'lpg', 'piped gas']):
            return 'Gas Bill'
        elif any(kw in text_lower for kw in ['phone', 'mobile', 'telecom']):
            return 'Phone Bill'
        elif any(kw in text_lower for kw in ['internet', 'broadband', 'wifi']):
            return 'Internet Bill'
        else:
            return 'Utility Bill'
    
    def _extract_billing_period(self, text: str) -> str:
        """Extract billing period"""
        labels = ['billing period', 'bill period', 'billing cycle']
        
        period = self.find_field_value(text, labels)
        
        if not period:
            # Try to find date range
            date_range_pattern = r'(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})\s*(?:to|-)\s*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})'
            match = re.search(date_range_pattern, text)
            if match:
                period = f"{match.group(1)} to {match.group(2)}"
        
        return period if period else ""
