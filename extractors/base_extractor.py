"""
Base extractor class for all document types
"""
import re
from typing import Dict, Optional, List
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class BaseExtractor:
    """
    Base class for document-specific extractors
    """
    
    def __init__(self):
        self.date_patterns = [
            r'\d{1,2}[/-]\d{1,2}[/-]\d{2,4}',
            r'\d{1,2}\s+(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{2,4}',
            r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\s+\d{1,2},?\s+\d{2,4}'
        ]
        
        self.amount_pattern = r'(?:Rs\.?\s*|INR\s*|₹\s*)?(\d{1,3}(?:,\d{3})*(?:\.\d{2})?)'
    
    def extract(self, text: str) -> Dict:
        """
        Extract information from text
        To be implemented by subclasses
        
        Args:
            text: Extracted text from document
            
        Returns:
            Dictionary with extracted fields
        """
        raise NotImplementedError("Subclasses must implement extract method")
    
    def extract_dates(self, text: str) -> List[str]:
        """
        Extract all dates from text
        
        Args:
            text: Text to search
            
        Returns:
            List of date strings
        """
        dates = []
        for pattern in self.date_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            dates.extend(matches)
        return dates
    
    def extract_amounts(self, text: str) -> List[float]:
        """
        Extract all monetary amounts from text
        
        Args:
            text: Text to search
            
        Returns:
            List of amounts as floats
        """
        matches = re.findall(self.amount_pattern, text)
        amounts = []
        for match in matches:
            try:
                # Remove commas and convert to float
                amount = float(match.replace(',', ''))
                amounts.append(amount)
            except ValueError:
                continue
        return amounts
    
    def extract_emails(self, text: str) -> List[str]:
        """
        Extract email addresses from text
        
        Args:
            text: Text to search
            
        Returns:
            List of email addresses
        """
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        return re.findall(email_pattern, text)
    
    def extract_phone_numbers(self, text: str) -> List[str]:
        """
        Extract phone numbers from text
        
        Args:
            text: Text to search
            
        Returns:
            List of phone numbers
        """
        phone_pattern = r'(?:\+91|0)?[6-9]\d{9}'
        return re.findall(phone_pattern, text)
    
    def extract_pan_number(self, text: str) -> Optional[str]:
        """
        Extract PAN number from text
        
        Args:
            text: Text to search
            
        Returns:
            PAN number or None
        """
        pan_pattern = r'[A-Z]{5}[0-9]{4}[A-Z]{1}'
        matches = re.findall(pan_pattern, text.upper())
        return matches[0] if matches else None
    
    def extract_gstin(self, text: str) -> Optional[str]:
        """
        Extract GSTIN from text
        
        Args:
            text: Text to search
            
        Returns:
            GSTIN or None
        """
        gstin_pattern = r'[0-9]{2}[A-Z]{5}[0-9]{4}[A-Z]{1}[1-9A-Z]{1}Z[0-9A-Z]{1}'
        matches = re.findall(gstin_pattern, text.upper())
        return matches[0] if matches else None
    
    def find_field_value(self, text: str, field_labels: List[str]) -> Optional[str]:
        """
        Find value associated with a field label
        
        Args:
            text: Text to search
            field_labels: List of possible labels for the field
            
        Returns:
            Extracted value or None
        """
        for label in field_labels:
            # Create pattern to match label followed by value
            pattern = rf'{re.escape(label)}\s*:?\s*([^\n]+)'
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
    
    def calculate_confidence(self, extracted_fields: Dict, required_fields: List[str]) -> float:
        """
        Calculate confidence score based on extracted fields
        
        Args:
            extracted_fields: Dictionary of extracted fields
            required_fields: List of required field names
            
        Returns:
            Confidence score (0-1)
        """
        if not required_fields:
            return 1.0
        
        found = sum(
            1 for field in required_fields
            if extracted_fields.get(field) and extracted_fields[field] != ""
        )
        
        return found / len(required_fields)
