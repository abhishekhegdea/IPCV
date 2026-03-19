"""
Dataset Generator for Document Understanding
Generates realistic training samples for different document types and formats
"""
import json
from pathlib import Path
from typing import List, Dict

class DocumentDataset:
    """Generate training dataset for different document types with multiple formats"""
    
    def __init__(self):
        self.dataset_path = Path(__file__).parent / "training_data"
        self.dataset_path.mkdir(exist_ok=True)
    
    def generate_invoice_samples(self) -> List[Dict]:
        """Generate diverse invoice samples"""
        invoices = [
            {
                "text": """INVOICE
Invoice Number: INV-2024-001
Date: 15-Jan-2024
Bill To: John Smith, 123 Business Ave, Delhi
From: Thompson & Sons, 456 Industrial Park, Mumbai
GSTIN: 12345670 00070007
Tax Invoice
Item | Quantity | Rate | Amount
Product A | 10 | 500 | 5000
Service B | 5 | 1000 | 5000
Subtotal: 10000
SGST 9%: 900
CGST 9%: 900
Total Amount: 11800
Due Date: 05-Feb-2024
Payment Terms: Net 30""",
                "doc_type": "Invoice",
                "format": "Standard"
            },
            {
                "text": """COMMERCIAL INVOICE
Invoice # COM-2024-567
Issue Date: 22-Jan-2024
From: Global Exports Ltd
Address: Bangalore, India
GSTIN: 98765432 10009876
To: International Buyer, USA
Description of Goods: Electronics
HS Code: 8517.62
Quantity: 50 Units
Unit Price: $100
Total Value: $5000
Freight: $500
Insurance: $100
Total Invoice Value: $5600
Terms: CIF New York
Incoterms: CIF
Exporter GSTIN: 98765432 10009876""",
                "doc_type": "Invoice",
                "format": "Export"
            },
            {
                "text": """PROFORMA INVOICE
Proforma Invoice No: PF-2024-789
Date: 10-Jan-2024
Quotation Valid Until: 10-Feb-2024
Supplier: XYZ Manufacturing
Address: Chennai, Tamil Nadu
GSTIN: 11111111 22222222
Customer: ABC Traders
Contact: 9876543210
Product Details:
Item 1: Copper Wire - 100 kg @ ₹450/kg = ₹45,000
Item 2: Aluminum Sheet - 50 kg @ ₹300/kg = ₹15,000
Item 3: Steel Rod - 75 kg @ ₹250/kg = ₹18,750
Subtotal: ₹78,750
IGST 18%: ₹14,175
Total Proforma Value: ₹92,925
Note: This is a quotation and not a tax invoice
Payment Required: 50% advance, balance on delivery""",
                "doc_type": "Invoice",
                "format": "Proforma"
            }
        ]
        return invoices
    
    def generate_bill_samples(self) -> List[Dict]:
        """Generate diverse utility and business bill samples"""
        bills = [
            {
                "text": """ELECTRICITY BILL
Customer Account Number: DELHI-12345-6789
Billing Period: Jan 2024
Customer Name: Sharma Enterprises
Address: Plot 45, Industrial Area, Delhi
Previous Meter Reading: 54320 units
Current Meter Reading: 54890 units
Units Consumed: 570 units
Rate: ₹8.50 per unit
Electricity Charge: ₹4,845
Fixed Charge: ₹200
Tax: ₹500
Total Amount Due: ₹5,545
Due Date: 25-Jan-2024
Payment Modes: Online, Cheque, Cash""",
                "doc_type": "Bill",
                "format": "Utility"
            },
            {
                "text": """WATER SUPPLY BILL
Bill ID: WS-2024-98765
Billing Month: January 2024
Consumer Name: City Hospital
Consumer Number: 5647382
Meter Reading - Previous: 1200 KL
Meter Reading - Current: 1350 KL
Water Consumption: 150 KL
Rate: ₹45 per KL
Water Charges: ₹6,750
Sewerage Charges: ₹3,375
Tax & Others: ₹1,000
Total Payable: ₹11,125
Last Date of Payment: 31-Jan-2024
Payment Bank: State Bank of India""",
                "doc_type": "Bill",
                "format": "Utility"
            },
            {
                "text": """TELEPHONE BILL
Account Number: 98765432101
Service Provider: Telecom India
Billing Period: 01-Jan-2024 to 31-Jan-2024
Customer: Mr. Patel
Address: Sector 5, Gurugram
Mobile Number: +91-9876543210
Plan Details:
Monthly Plan: ₹599
Calls: 100 minutes @ ₹2/min = ₹200
Data Usage: 5 GB @ ₹100/GB = ₹500
SMS Pack: 50 SMS @ ₹1 = ₹50
Subtotal: ₹1,349
Taxes & Charges: ₹202
Total Amount Due: ₹1,551
Due Date: 08-Feb-2024
Payment Options: Online, Bank Transfer, Cash Counter""",
                "doc_type": "Bill",
                "format": "Telecom"
            },
            {
                "text": """BUSINESS SERVICE BILL
Invoice Period: January 2024
Bill No: BSB-2024-001
Bill To: Tech Solutions Pvt Ltd
Address: Mumbai, Maharashtra
From: IT Services & Support
Service Description:
Software Development: 160 hours @ ₹1500/hour = ₹240,000
Infrastructure Support: 20 hours @ ₹2000/hour = ₹40,000
Consulting Services: 10 hours @ ₹3000/hour = ₹30,000
Total Services: ₹310,000
IGST 18%: ₹55,800
Total Amount Due: ₹365,800
Payment Terms: Net 30 days from invoice date
GSTIN: 27AAACR5055K1Z0""",
                "doc_type": "Bill",
                "format": "Service"
            }
        ]
        return bills
    
    def generate_receipt_samples(self) -> List[Dict]:
        """Generate diverse receipt samples"""
        receipts = [
            {
                "text": """PAYMENT RECEIPT
Receipt No: RCP-2024-001
Date: 15-Jan-2024
Received From: Sharma Textiles
Amount: ₹50,000 (Fifty Thousand Only)
Receipt of Payment For: Invoice INV-2024-001 (Partial Payment)
Outstanding Balance: ₹25,000
Payment Method: NEFT
Transaction ID: NTRF20240115001
Received By: Ravi Kumar
Authorized Signature: _____
Date Stamp: 15-Jan-2024
Remarks: Received in part payment, further payment expected on 25-01-2024""",
                "doc_type": "Receipt",
                "format": "Payment"
            },
            {
                "text": """RETAIL RECEIPT
Date: 20-Jan-2024
Time: 14:35 PM
Store: City Shopping Mall, Delhi
Receipt ID: RET-20240120-12345
Items Purchased:
1. T-Shirt (Blue) - ₹499 x 2 = ₹998
2. Jeans (Black) - ₹1,299 x 1 = ₹1,299
3. Shoes (Sports) - ₹2,499 x 1 = ₹2,499
Subtotal: ₹4,796
Discount: -₹479
Subtotal after discount: ₹4,317
CGST 6%: ₹259
SGST 6%: ₹259
Total Amount Paid: ₹4,835
Payment Method: Credit Card
Return Policy: 30 days with receipt
Thank you for shopping!""",
                "doc_type": "Receipt",
                "format": "Retail"
            },
            {
                "text": """MEDICAL BILL & RECEIPT
Hospital Name: Apollo Hospitals
Receipt No: MED-2024-5678
Date of Admission: 10-Jan-2024
Date of Discharge: 12-Jan-2024
Patient Name: Mrs. Priya Singh
Patient ID: APO-2024-98765
Services Rendered:
Room Charge (2 nights): ₹8,000
Doctor Consultation: ₹2,000
Surgery (Appendicitis): ₹45,000
Anesthesia: ₹5,000
Laboratory Tests: ₹3,500
Medications: ₹2,100
Nursing Care: ₹1,500
Total Bill Amount: ₹67,100
Insurance Covered: ₹50,000
Patient Paid: ₹17,100
Payment Date: 12-Jan-2024
Payment Method: Card + Insurance""",
                "doc_type": "Receipt",
                "format": "Medical"
            }
        ]
        return receipts
    
    def generate_gst_samples(self) -> List[Dict]:
        """Generate GST document samples"""
        gst_docs = [
            {
                "text": """GST RETURN SUMMARY
GSTIN: 12345670 00070007
Legal Name: Thompson & Sons
Return Period: January 2024
Filed Date: 15-Feb-2024
Return Type: GSTR-1 (Outward Supplies)
Total Taxable Supplies: ₹500,000
SGST @ 9%: ₹45,000
CGST @ 9%: ₹45,000
IGST @ 18%: ₹5,000
Total Tax: ₹95,000
ITC Available: ₹35,000
Tax Payable: ₹60,000
Status: Filed Successfully
Acknowledgement No: 12345670000700071245""",
                "doc_type": "GST Document",
                "format": "GST Return"
            },
            {
                "text": """GST INVOICE
GSTIN: 27AAACR5055K1Z0
Supplier: Digital Marketing Solutions
Invoice Number: GST-INV-2024-001
Invoice Date: 18-Jan-2024
Place of Supply: Maharashtra
Recipient GSTIN: 08AABCT1234H1Z0
Recipient Name: Brand Agency India
Bill To: Brand Agency India, Pune
Items:
1. Digital Marketing Services - ₹100,000
2. Content Creation - ₹50,000
3. Analytics & Reporting - ₹25,000
Subtotal: ₹175,000
SGST @ 9%: ₹15,750
CGST @ 9%: ₹15,750
Total Invoice Value: ₹206,500
Payment Terms: Net 15
Invoice Category: Service""",
                "doc_type": "GST Document",
                "format": "GST Invoice"
            }
        ]
        return gst_docs
    
    def generate_pan_samples(self) -> List[Dict]:
        """Generate PAN card samples"""
        pan_docs = [
            {
                "text": """PAN CARD
PAN: AAACR5055K1Z0
Name: Rajesh Kumar Sharma
Father's Name: Kumar Lal Sharma
Date of Birth: 25-Mar-1975
Gender: Male
Aadhar-linked: Yes
Issue Date: 10-Jan-2012
Jurisdiction: Delhi
PAN Status: Active
Last Updated: 15-Jan-2024""",
                "doc_type": "PAN Card",
                "format": "Individual"
            },
            {
                "text": """PAN CERTIFICATE - BUSINESS
PAN: AAACR5055K1Z0
Entity Name: Thompson & Sons Pvt Ltd
Type: Company
Date of Incorporation: 20-Feb-2010
Address: 456 Industrial Park, Mumbai
Principal Place of Business: Mumbai
PAN Status: Active
Registered with: Ministry of Corporate Affairs
Last Return Filed: 31-Mar-2023
Income Tax Assessment: Completed""",
                "doc_type": "PAN Card",
                "format": "Business"
            }
        ]
        return pan_docs
    
    def save_dataset(self):
        """Save complete dataset to JSON files"""
        dataset = {
            "invoices": self.generate_invoice_samples(),
            "bills": self.generate_bill_samples(),
            "receipts": self.generate_receipt_samples(),
            "gst": self.generate_gst_samples(),
            "pan": self.generate_pan_samples()
        }
        
        # Save complete dataset
        dataset_file = self.dataset_path / "training_dataset.json"
        with open(dataset_file, 'w', encoding='utf-8') as f:
            json.dump(dataset, f, indent=2, ensure_ascii=False)
        
        # Save flattened dataset for ML training
        all_samples = []
        for doc_type in dataset:
            for sample in dataset[doc_type]:
                all_samples.append(sample)
        
        ml_dataset_file = self.dataset_path / "ml_training_data.json"
        with open(ml_dataset_file, 'w', encoding='utf-8') as f:
            json.dump(all_samples, f, indent=2, ensure_ascii=False)
        
        print("[OK] Dataset saved to {}".format(self.dataset_path))
        print("  - Full dataset: {}".format(dataset_file))
        print("  - ML dataset: {}".format(ml_dataset_file))
        print("  - Total samples: {}".format(len(all_samples)))
        
        return dataset

if __name__ == "__main__":
    generator = DocumentDataset()
    dataset = generator.save_dataset()
    
    # Print summary
    print("\nDataset Summary:")
    for doc_type, samples in dataset.items():
        print("  {}: {} samples".format(doc_type.upper(), len(samples)))
