"""
CSV Generator Module
Generates structured CSV outputs for processed documents
"""
import csv
import pandas as pd
from pathlib import Path
from typing import List, Dict
import logging
from datetime import datetime
from config import CSV_COLUMNS, OUTPUT_DIR

logger = logging.getLogger(__name__)


class CSVGenerator:
    """
    Generates CSV files for each document type
    """
    
    def __init__(self, output_dir: Path = OUTPUT_DIR):
        self.output_dir = output_dir
        self.csv_columns = CSV_COLUMNS
    
    def generate_csv(self, documents: List[Dict], doc_type: str) -> str:
        """
        Generate CSV file for a specific document type
        
        Args:
            documents: List of processed documents
            doc_type: Type of documents
            
        Returns:
            Path to generated CSV file
        """
        if not documents:
            logger.warning(f"No documents to generate CSV for type: {doc_type}")
            return ""
        
        # Get columns for this document type
        columns = self.csv_columns.get(doc_type, [])
        if not columns:
            logger.error(f"No CSV column definition for document type: {doc_type}")
            return ""
        
        # Prepare data
        csv_data = []
        for doc in documents:
            row = self._prepare_row(doc, columns)
            csv_data.append(row)
        
        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{doc_type.replace(' ', '_').lower()}_{timestamp}.csv"
        filepath = self.output_dir / filename
        
        # Write CSV
        try:
            df = pd.DataFrame(csv_data, columns=columns)
            df.to_csv(filepath, index=False, encoding='utf-8-sig')
            logger.info(f"Generated CSV: {filepath} with {len(csv_data)} records")
            return str(filepath)
        except Exception as e:
            logger.error(f"Error generating CSV: {str(e)}")
            return ""
    
    def generate_all_csvs(self, all_documents: Dict[str, List[Dict]]) -> Dict[str, str]:
        """
        Generate CSV files for all document types
        
        Args:
            all_documents: Dictionary mapping doc_type to list of documents
            
        Returns:
            Dictionary mapping doc_type to CSV filepath
        """
        csv_files = {}
        
        for doc_type, documents in all_documents.items():
            if documents:
                filepath = self.generate_csv(documents, doc_type)
                if filepath:
                    csv_files[doc_type] = filepath
        
        logger.info(f"Generated {len(csv_files)} CSV files")
        return csv_files
    
    def generate_summary_csv(self, all_documents: List[Dict]) -> str:
        """
        Generate a summary CSV with all documents
        
        Args:
            all_documents: List of all processed documents
            
        Returns:
            Path to summary CSV file
        """
        if not all_documents:
            logger.warning("No documents to generate summary CSV")
            return ""
        
        # Common columns across all document types
        summary_columns = [
            'file_name', 'document_type', 'classification_confidence',
            'extraction_confidence', 'validation_status', 'key_identifier',
            'amount', 'date', 'processing_status'
        ]
        
        summary_data = []
        for doc in all_documents:
            row = {
                'file_name': doc.get('file_name', ''),
                'document_type': doc.get('document_type', ''),
                'classification_confidence': doc.get('classification_confidence', 0),
                'extraction_confidence': doc.get('extraction_confidence', 0),
                'validation_status': doc.get('validation_status', 'Unknown'),
                'key_identifier': self._get_key_identifier(doc),
                'amount': self._get_amount(doc),
                'date': self._get_date(doc),
                'processing_status': doc.get('processing_status', 'Success')
            }
            summary_data.append(row)
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"summary_{timestamp}.csv"
        filepath = self.output_dir / filename
        
        # Write CSV
        try:
            df = pd.DataFrame(summary_data, columns=summary_columns)
            df.to_csv(filepath, index=False, encoding='utf-8-sig')
            logger.info(f"Generated summary CSV: {filepath} with {len(summary_data)} records")
            return str(filepath)
        except Exception as e:
            logger.error(f"Error generating summary CSV: {str(e)}")
            return ""
    
    def _prepare_row(self, doc: Dict, columns: List[str]) -> Dict:
        """
        Prepare a row of data with specified columns
        
        Args:
            doc: Document data
            columns: List of column names
            
        Returns:
            Dictionary with column values
        """
        row = {}
        for col in columns:
            # Handle special formatting
            value = doc.get(col, '')
            
            # Format lists as comma-separated strings
            if isinstance(value, list):
                value = ', '.join(str(v) for v in value)
            
            # Format dictionaries as strings
            elif isinstance(value, dict):
                value = str(value)
            
            # Format floats
            elif isinstance(value, float):
                value = round(value, 2)
            
            row[col] = value
        
        return row
    
    def _get_key_identifier(self, doc: Dict) -> str:
        """Get the primary identifier based on document type"""
        doc_type = doc.get('document_type', '')
        
        identifiers = {
            'Invoice': 'invoice_number',
            'Bill': 'bill_number',
            'Receipt': 'receipt_number',
            'PAN Card': 'pan_number',
            'GST Document': 'gstin'
        }
        
        field = identifiers.get(doc_type, '')
        return str(doc.get(field, ''))
    
    def _get_amount(self, doc: Dict) -> float:
        """Get the primary amount based on document type"""
        # Try different amount fields
        amount_fields = ['total_amount', 'amount', 'bill_amount']
        
        for field in amount_fields:
            if field in doc and doc[field]:
                try:
                    return float(doc[field])
                except (ValueError, TypeError):
                    continue
        
        return 0.0
    
    def _get_date(self, doc: Dict) -> str:
        """Get the primary date based on document type"""
        # Try different date fields
        date_fields = [
            'invoice_date', 'bill_date', 'receipt_date',
            'date', 'transaction_date'
        ]
        
        for field in date_fields:
            if field in doc and doc[field]:
                return str(doc[field])
        
        return ''
    
    def append_to_master_csv(self, doc: Dict, doc_type: str):
        """
        Append a document to the master CSV file
        Useful for incremental processing
        
        Args:
            doc: Document data
            doc_type: Type of document
        """
        master_file = self.output_dir / f"{doc_type.replace(' ', '_').lower()}_master.csv"
        columns = self.csv_columns.get(doc_type, [])
        
        if not columns:
            logger.error(f"No columns defined for {doc_type}")
            return
        
        row = self._prepare_row(doc, columns)
        
        # Check if file exists
        file_exists = master_file.exists()
        
        try:
            with open(master_file, 'a', newline='', encoding='utf-8-sig') as f:
                writer = csv.DictWriter(f, fieldnames=columns)
                
                # Write header if new file
                if not file_exists:
                    writer.writeheader()
                
                writer.writerow(row)
            
            logger.debug(f"Appended to master CSV: {master_file}")
            
        except Exception as e:
            logger.error(f"Error appending to master CSV: {str(e)}")
    
    def generate_excel_report(self, all_documents: Dict[str, List[Dict]]) -> str:
        """
        Generate an Excel file with separate sheets for each document type
        
        Args:
            all_documents: Dictionary mapping doc_type to list of documents
            
        Returns:
            Path to Excel file
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"document_report_{timestamp}.xlsx"
        filepath = self.output_dir / filename
        
        try:
            with pd.ExcelWriter(filepath, engine='openpyxl') as writer:
                for doc_type, documents in all_documents.items():
                    if documents:
                        columns = self.csv_columns.get(doc_type, [])
                        if not columns:
                            continue
                        
                        # Prepare data
                        data = [self._prepare_row(doc, columns) for doc in documents]
                        df = pd.DataFrame(data, columns=columns)
                        
                        # Write to sheet (truncate sheet name to 31 chars - Excel limit)
                        sheet_name = doc_type[:31]
                        df.to_excel(writer, sheet_name=sheet_name, index=False)
                
                # Add summary sheet
                summary_data = []
                for doc_type, documents in all_documents.items():
                    summary_data.append({
                        'Document Type': doc_type,
                        'Count': len(documents),
                        'Total Amount': sum(self._get_amount(doc) for doc in documents)
                    })
                
                summary_df = pd.DataFrame(summary_data)
                summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            logger.info(f"Generated Excel report: {filepath}")
            return str(filepath)
            
        except Exception as e:
            logger.error(f"Error generating Excel report: {str(e)}")
            return ""
