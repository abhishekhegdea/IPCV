"""
Main Orchestration Script
Coordinates all modules to process financial documents
"""
import os
import sys
import shutil
import logging
from pathlib import Path
from typing import Dict, List
from datetime import datetime
from tqdm import tqdm

from config import (
    INPUT_DIR, OUTPUT_DIR, LOGS_DIR, SEGREGATED_DIRS,
    LOG_FORMAT, LOG_LEVEL
)
from ocr_extractor import OCRExtractor
from classifier import DocumentClassifier
from validator import DataValidator
from csv_generator import CSVGenerator

# Import extractors
from extractors.invoice_extractor import InvoiceExtractor
from extractors.bill_extractor import BillExtractor
from extractors.receipt_extractor import ReceiptExtractor
from extractors.pan_extractor import PANExtractor
from extractors.gst_extractor import GSTExtractor

# Setup logging
logging.basicConfig(
    level=getattr(logging, LOG_LEVEL),
    format=LOG_FORMAT,
    handlers=[
        logging.FileHandler(LOGS_DIR / f"processing_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class DocumentProcessor:
    """
    Main document processing pipeline
    """
    
    def __init__(self):
        self.ocr_extractor = OCRExtractor()
        self.classifier = DocumentClassifier()
        self.validator = DataValidator()
        self.csv_generator = CSVGenerator()
        
        # Initialize extractors
        self.extractors = {
            'Invoice': InvoiceExtractor(),
            'Bill': BillExtractor(),
            'Receipt': ReceiptExtractor(),
            'PAN Card': PANExtractor(),
            'GST Document': GSTExtractor()
        }
        
        logger.info("Document Processor initialized")
    
    def process_document(self, file_path: Path) -> Dict:
        """
        Process a single document
        
        Args:
            file_path: Path to document image
            
        Returns:
            Dictionary with processing results
        """
        logger.info(f"Processing: {file_path.name}")
        
        result = {
            'file_name': file_path.name,
            'file_path': str(file_path),
            'processing_status': 'Failed',
            'errors': []
        }
        
        try:
            # Step 1: Extract text using OCR
            logger.debug("Step 1: OCR extraction")
            ocr_result = self.ocr_extractor.extract_text(str(file_path))
            
            if ocr_result.get('error'):
                result['errors'].append(f"OCR Error: {ocr_result['error']}")
                return result
            
            extracted_text = ocr_result.get('text', '')
            if not extracted_text or len(extracted_text) < 10:
                result['errors'].append("Insufficient text extracted")
                result['document_type'] = 'Unknown'
                return result
            
            # Step 2: Classify document
            logger.debug("Step 2: Classification")
            doc_type, classification_conf, class_details = self.classifier.classify(extracted_text)
            
            result['document_type'] = doc_type
            result['classification_confidence'] = classification_conf
            result['classification_details'] = class_details
            
            if doc_type == 'Unknown':
                result['extracted_text_preview'] = extracted_text[:200]
                result['reason'] = class_details.get('reason', 'Could not classify')
                result['processing_status'] = 'Classified as Unknown'
                return result
            
            # Step 3: Extract information
            logger.debug(f"Step 3: Information extraction for {doc_type}")
            extractor = self.extractors.get(doc_type)
            
            if not extractor:
                result['errors'].append(f"No extractor available for {doc_type}")
                return result
            
            extracted_data = extractor.extract(extracted_text)
            result.update(extracted_data)
            
            # Step 4: Validate extracted data
            logger.debug("Step 4: Validation")
            is_valid, validation_errors = self.validator.validate(doc_type, extracted_data)
            
            result['validation_status'] = 'Valid' if is_valid else 'Invalid'
            result['validation_errors'] = validation_errors
            
            if validation_errors:
                result['errors'].extend(validation_errors)
            
            # Step 5: Segregate document
            logger.debug("Step 5: Segregation")
            segregated_path = self._segregate_document(file_path, doc_type)
            result['segregated_path'] = str(segregated_path) if segregated_path else ''
            
            result['processing_status'] = 'Success'
            logger.info(f"Successfully processed {file_path.name} as {doc_type}")
            
        except Exception as e:
            logger.error(f"Error processing {file_path.name}: {str(e)}", exc_info=True)
            result['errors'].append(f"Processing error: {str(e)}")
        
        return result
    
    def process_batch(self, input_dir: Path = INPUT_DIR) -> Dict:
        """
        Process all documents in input directory
        
        Args:
            input_dir: Directory containing documents
            
        Returns:
            Dictionary with processing results
        """
        logger.info(f"Starting batch processing from: {input_dir}")
        
        # Get all image files
        image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.pdf']
        image_files = []
        
        for ext in image_extensions:
            image_files.extend(input_dir.glob(f'*{ext}'))
            image_files.extend(input_dir.glob(f'*{ext.upper()}'))
        
        if not image_files:
            logger.warning(f"No documents found in {input_dir}")
            return {
                'total_processed': 0,
                'successful': 0,
                'failed': 0,
                'documents': []
            }
        
        logger.info(f"Found {len(image_files)} documents to process")
        
        # Process each document
        all_results = []
        documents_by_type = {
            'Invoice': [],
            'Bill': [],
            'Receipt': [],
            'PAN Card': [],
            'GST Document': [],
            'Unknown': []
        }
        
        for file_path in tqdm(image_files, desc="Processing documents"):
            result = self.process_document(file_path)
            all_results.append(result)
            
            # Group by document type
            doc_type = result.get('document_type', 'Unknown')
            if doc_type in documents_by_type:
                documents_by_type[doc_type].append(result)
        
        # Generate CSVs
        logger.info("Generating CSV reports")
        csv_files = self.csv_generator.generate_all_csvs(documents_by_type)
        
        # Generate summary CSV
        summary_csv = self.csv_generator.generate_summary_csv(all_results)
        
        # Generate Excel report (optional)
        try:
            excel_report = self.csv_generator.generate_excel_report(documents_by_type)
        except Exception as e:
            logger.warning(f"Could not generate Excel report: {str(e)}")
            excel_report = None
        
        # Cross-validate documents
        logger.info("Performing cross-validation")
        cross_validation = self.validator.cross_validate_documents(all_results)
        
        # Compile statistics
        successful = sum(1 for r in all_results if r.get('processing_status') == 'Success')
        failed = len(all_results) - successful
        
        results_summary = {
            'total_processed': len(all_results),
            'successful': successful,
            'failed': failed,
            'documents_by_type': {k: len(v) for k, v in documents_by_type.items()},
            'csv_files': csv_files,
            'summary_csv': summary_csv,
            'excel_report': excel_report,
            'cross_validation': cross_validation,
            'documents': all_results
        }
        
        # Print summary
        self._print_summary(results_summary)
        
        logger.info("Batch processing completed")
        return results_summary
    
    def _segregate_document(self, file_path: Path, doc_type: str) -> Path:
        """
        Copy document to type-specific folder
        
        Args:
            file_path: Original file path
            doc_type: Document type
            
        Returns:
            Path to segregated file
        """
        try:
            target_dir = SEGREGATED_DIRS.get(doc_type, SEGREGATED_DIRS['Unknown'])
            target_path = target_dir / file_path.name
            
            # Handle duplicate names
            counter = 1
            while target_path.exists():
                stem = file_path.stem
                suffix = file_path.suffix
                target_path = target_dir / f"{stem}_{counter}{suffix}"
                counter += 1
            
            shutil.copy2(file_path, target_path)
            logger.debug(f"Segregated to: {target_path}")
            return target_path
            
        except Exception as e:
            logger.error(f"Error segregating document: {str(e)}")
            return None
    
    def _print_summary(self, results: Dict):
        """Print processing summary"""
        print("\n" + "="*60)
        print("DOCUMENT PROCESSING SUMMARY")
        print("="*60)
        print(f"Total Documents Processed: {results['total_processed']}")
        print(f"Successful: {results['successful']}")
        print(f"Failed: {results['failed']}")
        print("\nDocuments by Type:")
        for doc_type, count in results['documents_by_type'].items():
            print(f"  {doc_type}: {count}")
        
        print("\nGenerated Files:")
        for doc_type, csv_file in results.get('csv_files', {}).items():
            print(f"  {doc_type}: {Path(csv_file).name}")
        
        if results.get('summary_csv'):
            print(f"\nSummary CSV: {Path(results['summary_csv']).name}")
        
        if results.get('excel_report'):
            print(f"Excel Report: {Path(results['excel_report']).name}")
        
        # Print validation warnings
        cross_val = results.get('cross_validation', {})
        if cross_val.get('duplicates'):
            print(f"\n⚠ Warning: Found {len(cross_val['duplicates'])} duplicate documents")
            for dup in cross_val['duplicates'][:5]:  # Show first 5
                print(f"  - {dup['type']} #{dup['number']}: {dup['files']}")
        
        print("\nAll outputs saved to:", OUTPUT_DIR)
        print("="*60 + "\n")


def main():
    """Main entry point"""
    print("\n" + "="*60)
    print("INTELLIGENT DOCUMENT UNDERSTANDING SYSTEM")
    print("For Chartered Accountant Firms")
    print("="*60 + "\n")
    
    # Check if input directory has files
    if not INPUT_DIR.exists():
        print(f"Error: Input directory not found: {INPUT_DIR}")
        print(f"Please create it and place your documents there.")
        return
    
    # Count files
    image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.pdf']
    file_count = sum(len(list(INPUT_DIR.glob(f'*{ext}'))) for ext in image_extensions)
    
    if file_count == 0:
        print(f"No documents found in {INPUT_DIR}")
        print(f"Supported formats: {', '.join(image_extensions)}")
        print("\nPlease place your documents in the input_documents folder and run again.")
        return
    
    print(f"Found {file_count} documents to process\n")
    
    # Initialize processor
    try:
        processor = DocumentProcessor()
    except Exception as e:
        print(f"Error initializing processor: {str(e)}")
        logger.error(f"Initialization error: {str(e)}", exc_info=True)
        return
    
    # Process documents
    try:
        results = processor.process_batch()
        
        # Save detailed results to JSON (optional)
        import json
        results_file = OUTPUT_DIR / f"processing_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        
        # Remove non-serializable fields
        serializable_results = {
            'total_processed': results['total_processed'],
            'successful': results['successful'],
            'failed': results['failed'],
            'documents_by_type': results['documents_by_type'],
            'csv_files': results['csv_files'],
            'summary_csv': results['summary_csv'],
            'cross_validation': results['cross_validation']
        }
        
        with open(results_file, 'w', encoding='utf-8') as f:
            json.dump(serializable_results, f, indent=2, ensure_ascii=False)
        
        print(f"\nDetailed results saved to: {results_file.name}")
        
    except Exception as e:
        print(f"\nError during processing: {str(e)}")
        logger.error(f"Processing error: {str(e)}", exc_info=True)
        return
    
    print("\nProcessing complete! Check the output folder for results.")


if __name__ == "__main__":
    main()
