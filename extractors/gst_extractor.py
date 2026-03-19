"""
GST Document Information Extractor
"""
import re
from typing import Dict
import logging
from extractors.base_extractor import BaseExtractor

logger = logging.getLogger(__name__)


class GSTExtractor(BaseExtractor):
    """
    Extracts information from GST documents (tax invoices)
    """
    
    def __init__(self):
        super().__init__()
        self.required_fields = ['gstin', 'invoice_number', 'total_amount']
    
    def extract(self, text: str) -> Dict:
        """
        Extract GST document information from text
        
        Args:
            text: Extracted text from GST document
            
        Returns:
            Dictionary with extracted GST document fields
        """
        extracted = {
            'gstin': self._extract_gstin(text),
            'invoice_number': self._extract_invoice_number(text),
            'invoice_date': self._extract_invoice_date(text),
            'vendor_name': self._extract_vendor_name(text),
            'vendor_gstin': self._extract_vendor_gstin(text),
            'customer_gstin': self._extract_customer_gstin(text),
            'place_of_supply': self._extract_place_of_supply(text),
            'taxable_amount': self._extract_taxable_amount(text),
            'cgst': self._extract_cgst(text),
            'sgst': self._extract_sgst(text),
            'igst': self._extract_igst(text),
            'total_amount': self._extract_total_amount(text),
            'hsn_codes': self._extract_hsn_codes(text)
        }
        
        # Calculate confidence
        confidence = self.calculate_confidence(extracted, self.required_fields)
        extracted['extraction_confidence'] = confidence
        
        logger.info(f"GST document extraction completed with confidence: {confidence:.2f}")
        return extracted
    
    def _extract_gstin(self, text: str) -> str:
        """Extract primary GSTIN (usually vendor's)"""
        return self.extract_gstin(text) or ""
    
    def _extract_vendor_gstin(self, text: str) -> str:
        """Extract vendor/seller GSTIN"""
        # Look for GSTIN near "seller" or at the top
        lines = text.split('\n')
        
        for i, line in enumerate(lines[:15]):
            if any(kw in line.lower() for kw in ['seller', 'vendor', 'from', 'gstin']):
                # Check this line and next few lines for GSTIN
                for j in range(i, min(i + 3, len(lines))):
                    gstin = self.extract_gstin(lines[j])
                    if gstin:
                        return gstin
        
        # Fallback: first GSTIN found
        return self.extract_gstin(text) or ""
    
    def _extract_customer_gstin(self, text: str) -> str:
        """Extract customer/buyer GSTIN"""
        # Look for GSTIN near "buyer" or "bill to"
        lines = text.split('\n')
        
        for i, line in enumerate(lines):
            if any(kw in line.lower() for kw in ['buyer', 'bill to', 'customer']):
                # Check next few lines for GSTIN
                for j in range(i + 1, min(i + 5, len(lines))):
                    gstin = self.extract_gstin(lines[j])
                    if gstin:
                        return gstin
        
        # Get all GSTINs and return second one if exists
        all_gstins = re.findall(
            r'[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}',
            text.upper()
        )
        return all_gstins[1] if len(all_gstins) > 1 else ""
    
    def _extract_invoice_number(self, text: str) -> str:
        """Extract invoice number"""
        labels = [
            'invoice no', 'invoice number', 'invoice#', 'tax invoice no',
            'bill no', 'document no'
        ]
        
        invoice_num = self.find_field_value(text, labels)
        
        if not invoice_num:
            pattern = r'(?:invoice|bill)[\s#:]*([A-Z0-9\-/]+)'
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                invoice_num = match.group(1)
        
        return invoice_num if invoice_num else ""
    
    def _extract_invoice_date(self, text: str) -> str:
        """Extract invoice date"""
        labels = ['invoice date', 'date', 'dated', 'bill date']
        
        date = self.find_field_value(text, labels)
        
        if not date:
            dates = self.extract_dates(text)
            date = dates[0] if dates else ""
        
        return date
    
    def _extract_vendor_name(self, text: str) -> str:
        """Extract vendor name"""
        lines = text.split('\n')
        
        # Look for company name near GSTIN or at top
        for i, line in enumerate(lines[:10]):
            if 'gstin' in line.lower():
                # Company name is usually before GSTIN
                if i > 0:
                    return lines[i - 1].strip()
        
        # Fallback: first substantial line
        for line in lines[:5]:
            if line.strip() and len(line.strip()) > 5:
                return line.strip()
        
        return ""
    
    def _extract_place_of_supply(self, text: str) -> str:
        """Extract place of supply"""
        labels = ['place of supply', 'supply place', 'state']
        
        place = self.find_field_value(text, labels)
        return place if place else ""
    
    def _extract_taxable_amount(self, text: str) -> float:
        """Extract taxable/assessable amount"""
        pattern = r'(?:taxable|assessable|subtotal)\s*(?:value|amount)?\s*:?\s*(?:Rs\.?\s*|INR\s*|₹\s*)?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)'
        
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1).replace(',', ''))
            except ValueError:
                pass
        
        return 0.0
    
    def _extract_cgst(self, text: str) -> float:
        """Extract CGST amount"""
        return self._extract_tax_component(text, 'cgst')
    
    def _extract_sgst(self, text: str) -> float:
        """Extract SGST amount"""
        return self._extract_tax_component(text, 'sgst')
    
    def _extract_igst(self, text: str) -> float:
        """Extract IGST amount"""
        return self._extract_tax_component(text, 'igst')
    
    def _extract_tax_component(self, text: str, tax_type: str) -> float:
        """Extract specific GST component amount"""
        pattern = rf'{tax_type}\s*(?:@\s*[\d.]+%)?\s*:?\s*(?:Rs\.?\s*|INR\s*|₹\s*)?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)'
        
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1).replace(',', ''))
            except ValueError:
                pass
        
        return 0.0
    
    def _extract_total_amount(self, text: str) -> float:
        """Extract total invoice amount"""
        pattern = r'(?:total|grand total|invoice total)\s*:?\s*(?:Rs\.?\s*|INR\s*|₹\s*)?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)'
        
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1).replace(',', ''))
            except ValueError:
                pass
        
        # Fallback: largest amount
        amounts = self.extract_amounts(text)
        return max(amounts) if amounts else 0.0
    
    def _extract_hsn_codes(self, text: str) -> list:
        """Extract HSN/SAC codes"""
        # HSN codes are typically 4-8 digits
        hsn_pattern = r'(?:hsn|sac)[\s:]*(\d{4,8})'
        
        matches = re.findall(hsn_pattern, text, re.IGNORECASE)
        return list(set(matches))[:10]  # Return unique codes, limit to 10
