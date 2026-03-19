"""
Receipt Information Extractor
"""
import re
from typing import Dict
import logging
from extractors.base_extractor import BaseExtractor

logger = logging.getLogger(__name__)


class ReceiptExtractor(BaseExtractor):
    """
    Extracts information from receipts
    """
    
    def __init__(self):
        super().__init__()
        self.required_fields = ['receipt_number', 'receipt_date', 'amount']
    
    def extract(self, text: str) -> Dict:
        """
        Extract receipt information from text
        
        Args:
            text: Extracted text from receipt
            
        Returns:
            Dictionary with extracted receipt fields
        """
        extracted = {
            'receipt_number': self._extract_receipt_number(text),
            'receipt_date': self._extract_receipt_date(text),
            'received_from': self._extract_received_from(text),
            'amount': self._extract_amount(text),
            'payment_mode': self._extract_payment_mode(text),
            'purpose': self._extract_purpose(text),
            'receiver_name': self._extract_receiver_name(text),
            'transaction_id': self._extract_transaction_id(text)
        }
        
        # Calculate confidence
        confidence = self.calculate_confidence(extracted, self.required_fields)
        extracted['extraction_confidence'] = confidence
        
        logger.info(f"Receipt extraction completed with confidence: {confidence:.2f}")
        return extracted
    
    def _extract_receipt_number(self, text: str) -> str:
        """Extract receipt number"""
        labels = [
            'receipt no', 'receipt number', 'receipt#', 'receipt id',
            'voucher no', 'voucher number'
        ]
        
        receipt_num = self.find_field_value(text, labels)
        
        if not receipt_num:
            # Try pattern matching
            pattern = r'(?:receipt|voucher)[\s#:]*([A-Z0-9\-/]+)'
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                receipt_num = match.group(1)
        
        return receipt_num if receipt_num else ""
    
    def _extract_receipt_date(self, text: str) -> str:
        """Extract receipt date"""
        labels = ['date', 'receipt date', 'dated', 'transaction date']
        
        date = self.find_field_value(text, labels)
        
        if not date:
            dates = self.extract_dates(text)
            date = dates[0] if dates else ""
        
        return date
    
    def _extract_received_from(self, text: str) -> str:
        """Extract payer name"""
        labels = [
            'received from', 'from', 'payer', 'received with thanks from',
            'payment from', 'paid by'
        ]
        
        payer = self.find_field_value(text, labels)
        return payer if payer else ""
    
    def _extract_amount(self, text: str) -> float:
        """Extract payment amount"""
        # Look for amount keywords
        amount_pattern = r'(?:amount|sum of|received|paid|rs\.?)\s*:?\s*(?:Rs\.?\s*|INR\s*|₹\s*)?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)'
        
        match = re.search(amount_pattern, text, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1).replace(',', ''))
            except ValueError:
                pass
        
        # Fallback: get largest amount
        amounts = self.extract_amounts(text)
        return max(amounts) if amounts else 0.0
    
    def _extract_payment_mode(self, text: str) -> str:
        """Extract payment mode"""
        text_lower = text.lower()
        
        modes = {
            'cash': ['cash', 'in cash'],
            'cheque': ['cheque', 'check', 'chq'],
            'online': ['online', 'upi', 'neft', 'rtgs', 'imps'],
            'card': ['card', 'credit card', 'debit card'],
            'bank_transfer': ['bank transfer', 'wire transfer']
        }
        
        for mode, keywords in modes.items():
            if any(kw in text_lower for kw in keywords):
                return mode.replace('_', ' ').title()
        
        return ""
    
    def _extract_purpose(self, text: str) -> str:
        """Extract purpose of payment"""
        labels = [
            'towards', 'for', 'purpose', 'being', 'payment for',
            'in respect of', 'against'
        ]
        
        purpose = self.find_field_value(text, labels)
        return purpose if purpose else ""
    
    def _extract_receiver_name(self, text: str) -> str:
        """Extract receiver/issuer name"""
        # Usually at the top or bottom
        lines = text.split('\n')
        
        # Check last few lines for signature/name
        for line in reversed(lines[-5:]):
            if any(kw in line.lower() for kw in ['signature', 'authorized', 'received by']):
                continue
            if line.strip() and len(line.strip()) > 3:
                return line.strip()
        
        # Check top lines
        for line in lines[:5]:
            if line.strip() and len(line.strip()) > 3:
                return line.strip()
        
        return ""
    
    def _extract_transaction_id(self, text: str) -> str:
        """Extract transaction/reference ID"""
        labels = [
            'transaction id', 'txn id', 'reference no', 'ref no',
            'utr', 'transaction reference'
        ]
        
        txn_id = self.find_field_value(text, labels)
        
        if not txn_id:
            # Look for alphanumeric IDs
            pattern = r'(?:txn|transaction|ref|utr)[\s#:]*([A-Z0-9]{10,})'
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                txn_id = match.group(1)
        
        return txn_id if txn_id else ""
