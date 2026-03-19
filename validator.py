"""
Data Validation Module
Validates extracted information against business rules
"""
import re
from datetime import datetime
from typing import Dict, List, Tuple
import logging
from config import VALIDATION_RULES

logger = logging.getLogger(__name__)


class DataValidator:
    """
    Validates extracted data from documents
    """
    
    def __init__(self):
        self.validation_rules = VALIDATION_RULES
    
    def validate(self, doc_type: str, extracted_data: Dict) -> Tuple[bool, List[str]]:
        """
        Validate extracted data based on document type
        
        Args:
            doc_type: Type of document
            extracted_data: Dictionary of extracted fields
            
        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []
        
        # Call appropriate validation method based on document type
        if doc_type == "Invoice":
            errors = self._validate_invoice(extracted_data)
        elif doc_type == "Bill":
            errors = self._validate_bill(extracted_data)
        elif doc_type == "Receipt":
            errors = self._validate_receipt(extracted_data)
        elif doc_type == "PAN Card":
            errors = self._validate_pan_card(extracted_data)
        elif doc_type == "GST Document":
            errors = self._validate_gst_document(extracted_data)
        
        is_valid = len(errors) == 0
        
        if is_valid:
            logger.info(f"{doc_type} validation passed")
        else:
            logger.warning(f"{doc_type} validation failed with {len(errors)} errors")
        
        return is_valid, errors
    
    def _validate_invoice(self, data: Dict) -> List[str]:
        """Validate invoice data"""
        errors = []
        
        # Required fields
        if not data.get('invoice_number'):
            errors.append("Missing invoice number")
        
        if not data.get('invoice_date'):
            errors.append("Missing invoice date")
        else:
            if not self._validate_date(data['invoice_date']):
                errors.append(f"Invalid invoice date format: {data['invoice_date']}")
        
        if not data.get('total_amount') or data['total_amount'] == 0:
            errors.append("Missing or invalid total amount")
        elif data['total_amount'] < 0:
            errors.append("Total amount cannot be negative")
        
        # Validate amounts relationship
        if data.get('net_amount') and data.get('tax_amount') and data.get('total_amount'):
            expected_total = data['net_amount'] + data['tax_amount']
            actual_total = data['total_amount']
            # Allow small rounding differences
            if abs(expected_total - actual_total) > 1.0:
                errors.append(
                    f"Amount mismatch: Net({data['net_amount']}) + "
                    f"Tax({data['tax_amount']}) != Total({actual_total})"
                )
        
        # Validate due date if present
        if data.get('due_date'):
            if not self._validate_date(data['due_date']):
                errors.append(f"Invalid due date format: {data['due_date']}")
        
        return errors
    
    def _validate_bill(self, data: Dict) -> List[str]:
        """Validate bill data"""
        errors = []
        
        # Required fields
        if not data.get('bill_number'):
            errors.append("Missing bill number")
        
        if not data.get('bill_date'):
            errors.append("Missing bill date")
        else:
            if not self._validate_date(data['bill_date']):
                errors.append(f"Invalid bill date format: {data['bill_date']}")
        
        if not data.get('total_amount') or data['total_amount'] == 0:
            errors.append("Missing or invalid total amount")
        elif data['total_amount'] < 0:
            errors.append("Total amount cannot be negative")
        
        # Validate due date
        if data.get('due_date'):
            if not self._validate_date(data['due_date']):
                errors.append(f"Invalid due date format: {data['due_date']}")
        
        return errors
    
    def _validate_receipt(self, data: Dict) -> List[str]:
        """Validate receipt data"""
        errors = []
        
        # Required fields
        if not data.get('receipt_number'):
            errors.append("Missing receipt number")
        
        if not data.get('receipt_date'):
            errors.append("Missing receipt date")
        else:
            if not self._validate_date(data['receipt_date']):
                errors.append(f"Invalid receipt date format: {data['receipt_date']}")
        
        if not data.get('amount') or data['amount'] == 0:
            errors.append("Missing or invalid amount")
        elif data['amount'] < 0:
            errors.append("Amount cannot be negative")
        
        # At least one of received_from or purpose should be present
        if not data.get('received_from') and not data.get('purpose'):
            errors.append("Missing both payer information and purpose")
        
        return errors
    
    def _validate_pan_card(self, data: Dict) -> List[str]:
        """Validate PAN card data"""
        errors = []
        
        # PAN number is mandatory and must match pattern
        pan = data.get('pan_number', '')
        if not pan:
            errors.append("Missing PAN number")
        else:
            if not self._validate_pan(pan):
                errors.append(f"Invalid PAN number format: {pan}")
        
        # Name is required
        if not data.get('name'):
            errors.append("Missing name")
        elif len(data['name']) < 3:
            errors.append("Name too short")
        
        # Validate DOB if present
        if data.get('date_of_birth'):
            if not self._validate_date(data['date_of_birth']):
                errors.append(f"Invalid date of birth format: {data['date_of_birth']}")
        
        return errors
    
    def _validate_gst_document(self, data: Dict) -> List[str]:
        """Validate GST document data"""
        errors = []
        
        # GSTIN is mandatory
        gstin = data.get('gstin', '')
        if not gstin:
            errors.append("Missing GSTIN")
        else:
            if not self._validate_gstin(gstin):
                errors.append(f"Invalid GSTIN format: {gstin}")
        
        # Invoice number required
        if not data.get('invoice_number'):
            errors.append("Missing invoice number")
        
        # Invoice date required
        if not data.get('invoice_date'):
            errors.append("Missing invoice date")
        else:
            if not self._validate_date(data['invoice_date']):
                errors.append(f"Invalid invoice date format: {data['invoice_date']}")
        
        # Amount validations
        if not data.get('total_amount') or data['total_amount'] == 0:
            errors.append("Missing or invalid total amount")
        
        # Validate tax calculation
        taxable = data.get('taxable_amount', 0)
        cgst = data.get('cgst', 0)
        sgst = data.get('sgst', 0)
        igst = data.get('igst', 0)
        total = data.get('total_amount', 0)
        
        if taxable > 0 and total > 0:
            # CGST + SGST or IGST (not both)
            if (cgst > 0 or sgst > 0) and igst > 0:
                errors.append("Cannot have both CGST/SGST and IGST")
            
            # Calculate expected total
            expected_total = taxable + cgst + sgst + igst
            # Allow small rounding differences
            if abs(expected_total - total) > 1.0:
                errors.append(
                    f"GST calculation mismatch: Taxable({taxable}) + "
                    f"CGST({cgst}) + SGST({sgst}) + IGST({igst}) != Total({total})"
                )
        
        # Validate customer GSTIN if present
        if data.get('customer_gstin'):
            if not self._validate_gstin(data['customer_gstin']):
                errors.append(f"Invalid customer GSTIN: {data['customer_gstin']}")
        
        return errors
    
    def _validate_pan(self, pan: str) -> bool:
        """
        Validate PAN number format
        Format: AAAAA9999A
        """
        if not pan or len(pan) != 10:
            return False
        
        pattern = self.validation_rules['PAN']['pattern']
        return bool(re.match(pattern, pan.upper()))
    
    def _validate_gstin(self, gstin: str) -> bool:
        """
        Validate GSTIN format
        Format: 99AAAAA9999A9Z9
        """
        if not gstin or len(gstin) != 15:
            return False
        
        pattern = self.validation_rules['GSTIN']['pattern']
        return bool(re.match(pattern, gstin.upper()))
    
    def _validate_date(self, date_str: str) -> bool:
        """
        Validate date string against known formats
        
        Args:
            date_str: Date string to validate
            
        Returns:
            True if valid date format
        """
        if not date_str:
            return False
        
        # Try parsing with different formats
        for fmt in self.validation_rules['date_formats']:
            try:
                datetime.strptime(date_str.strip(), fmt)
                return True
            except ValueError:
                continue
        
        return False
    
    def validate_amount(self, amount: float, min_value: float = 0.0, 
                       max_value: float = None) -> Tuple[bool, str]:
        """
        Validate amount value
        
        Args:
            amount: Amount to validate
            min_value: Minimum allowed value
            max_value: Maximum allowed value (optional)
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if amount < min_value:
            return False, f"Amount {amount} is below minimum {min_value}"
        
        if max_value is not None and amount > max_value:
            return False, f"Amount {amount} exceeds maximum {max_value}"
        
        return True, ""
    
    def cross_validate_documents(self, documents: List[Dict]) -> Dict:
        """
        Perform cross-document validation
        Useful for detecting duplicates, inconsistencies
        
        Args:
            documents: List of processed documents
            
        Returns:
            Dictionary with validation results and warnings
        """
        results = {
            'duplicates': [],
            'inconsistencies': [],
            'warnings': []
        }
        
        # Check for duplicate invoice/bill numbers
        seen_numbers = {}
        
        for doc in documents:
            doc_type = doc.get('document_type')
            
            # Get identifying number based on document type
            number_field = {
                'Invoice': 'invoice_number',
                'Bill': 'bill_number',
                'Receipt': 'receipt_number',
                'GST Document': 'invoice_number'
            }.get(doc_type)
            
            if number_field:
                number = doc.get(number_field)
                if number:
                    key = f"{doc_type}:{number}"
                    if key in seen_numbers:
                        results['duplicates'].append({
                            'type': doc_type,
                            'number': number,
                            'files': [seen_numbers[key], doc.get('file_name')]
                        })
                    else:
                        seen_numbers[key] = doc.get('file_name')
        
        # Log results
        if results['duplicates']:
            logger.warning(f"Found {len(results['duplicates'])} duplicate documents")
        
        return results
