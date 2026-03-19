"""
OCR and Text Extraction Module
Extracts text from images and PDFs with preprocessing for better accuracy
"""
import cv2
import numpy as np
import pytesseract
from PIL import Image
from pathlib import Path
import logging
from typing import Dict, Optional, Tuple
import re

from config import OCR_LANG, OCR_CONFIG, IMAGE_PREPROCESSING

logger = logging.getLogger(__name__)

# Set Tesseract path - Try multiple locations
def _setup_tesseract():
    """Setup Tesseract with fallback paths"""
    candidates = [
        r"C:\Program Files\Tesseract-OCR\tesseract.exe",
        r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
        r"C:\Tesseract-OCR\tesseract.exe",
    ]
    
    from shutil import which
    which_result = which("tesseract")
    if which_result:
        candidates.insert(0, which_result)
    
    for path in candidates:
        if Path(path).exists():
            pytesseract.pytesseract.tesseract_cmd = path
            logger.info(f"✓ Using Tesseract at: {path}")
            return path
    
    logger.error(f"✗ Tesseract not found in any of: {candidates}")
    return None

TESS_PATH = _setup_tesseract()


class OCRExtractor:
    """
    Handles OCR and text extraction with image preprocessing
    """
    
    def __init__(self):
        self.preprocessing_config = IMAGE_PREPROCESSING
        self.ocr_config = OCR_CONFIG
        self.ocr_lang = OCR_LANG
    
    def extract_text(self, image_path: str) -> Dict:
        """
        Extract text from image with preprocessing
        
        Args:
            image_path: Path to the image file
            
        Returns:
            Dictionary with extracted text and metadata
        """
        try:
            logger.info(f"Processing image: {image_path}")
            
            # Load image
            image = self._load_image(image_path)
            if image is None:
                return {
                    "text": "",
                    "confidence": 0.0,
                    "error": "Failed to load image"
                }
            
            # Preprocess image
            processed_image = self._preprocess_image(image)
            
            # Extract text using OCR
            text, confidence = self._perform_ocr(processed_image)
            
            # Post-process text
            cleaned_text = self._clean_text(text)
            
            logger.info(
                f"Text extraction completed. Length: {len(cleaned_text)}, "
                f"Confidence: {confidence:.2f}"
            )
            
            return {
                "text": cleaned_text,
                "raw_text": text,
                "confidence": confidence,
                "image_path": image_path,
                "preprocessing_applied": True
            }
            
        except Exception as e:
            logger.error(f"Error extracting text from {image_path}: {str(e)}")
            return {
                "text": "",
                "confidence": 0.0,
                "error": str(e)
            }
    
    def _load_image(self, image_path: str) -> Optional[np.ndarray]:
        """
        Load image from file
        
        Args:
            image_path: Path to image
            
        Returns:
            Numpy array of image or None if failed
        """
        try:
            # Try loading with OpenCV
            image = cv2.imread(image_path)
            if image is not None:
                return image
            
            # Fallback to PIL
            pil_image = Image.open(image_path)
            image = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
            return image
            
        except Exception as e:
            logger.error(f"Error loading image: {str(e)}")
            return None
    
    def _preprocess_image(self, image: np.ndarray) -> np.ndarray:
        """
        Apply preprocessing steps to improve OCR accuracy
        
        Args:
            image: Input image
            
        Returns:
            Preprocessed image
        """
        try:
            # Convert to grayscale
            if len(image.shape) == 3:
                gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            else:
                gray = image
            
            # Resize image if configured
            if self.preprocessing_config.get("resize_factor", 1.0) != 1.0:
                resize_factor = self.preprocessing_config["resize_factor"]
                height, width = gray.shape
                gray = cv2.resize(
                    gray,
                    (int(width * resize_factor), int(height * resize_factor)),
                    interpolation=cv2.INTER_CUBIC
                )
            
            # Denoise
            if self.preprocessing_config.get("denoise", False):
                gray = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)
            
            # Deskew (straighten tilted images)
            if self.preprocessing_config.get("deskew", False):
                gray = self._deskew_image(gray)
            
            # Apply thresholding
            if self.preprocessing_config.get("threshold", False):
                # Try adaptive threshold for better results with varying lighting
                gray = cv2.adaptiveThreshold(
                    gray, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
                    cv2.THRESH_BINARY, 11, 2
                )
            
            logger.debug("Image preprocessing completed")
            return gray
            
        except Exception as e:
            logger.warning(f"Error in preprocessing: {str(e)}, using original image")
            return image
    
    def _deskew_image(self, image: np.ndarray) -> np.ndarray:
        """
        Deskew tilted image
        
        Args:
            image: Grayscale image
            
        Returns:
            Deskewed image
        """
        try:
            # Detect edges
            edges = cv2.Canny(image, 50, 150, apertureSize=3)
            
            # Detect lines using Hough transform
            lines = cv2.HoughLines(edges, 1, np.pi / 180, 200)
            
            if lines is not None and len(lines) > 0:
                # Calculate average angle
                angles = []
                for rho, theta in lines[:, 0]:
                    angle = np.degrees(theta) - 90
                    angles.append(angle)
                
                median_angle = np.median(angles)
                
                # Rotate image if angle is significant
                if abs(median_angle) > 0.5:
                    (h, w) = image.shape
                    center = (w // 2, h // 2)
                    M = cv2.getRotationMatrix2D(center, median_angle, 1.0)
                    rotated = cv2.warpAffine(
                        image, M, (w, h),
                        flags=cv2.INTER_CUBIC,
                        borderMode=cv2.BORDER_REPLICATE
                    )
                    return rotated
            
            return image
            
        except Exception as e:
            logger.debug(f"Deskew failed: {str(e)}")
            return image
    
    def _perform_ocr(self, image: np.ndarray) -> Tuple[str, float]:
        """
        Perform OCR on preprocessed image
        
        Args:
            image: Preprocessed image
            
        Returns:
            Tuple of (extracted_text, confidence_score)
        """
        try:
            logger.debug(f"Starting OCR with lang={self.ocr_lang}, config={self.ocr_config}")
            
            # Ensure Tesseract is available
            if not TESS_PATH:
                raise RuntimeError("Tesseract OCR is not installed or not found in PATH")
            
            # Get detailed OCR data
            try:
                ocr_data = pytesseract.image_to_data(
                    image,
                    lang=self.ocr_lang,
                    config=self.ocr_config,
                    output_type=pytesseract.Output.DICT
                )
            except Exception as e:
                logger.warning(f"image_to_data failed: {e}, trying simple extraction")
                ocr_data = {'conf': []}
            
            # Extract text
            text = pytesseract.image_to_string(
                image,
                lang=self.ocr_lang,
                config=self.ocr_config
            )
            
            # Calculate average confidence
            confidences = []
            try:
                confidences = [
                    int(conf) for conf in ocr_data.get('conf', [])
                    if conf != '-1' and str(conf).strip().isdigit()
                ]
            except (ValueError, TypeError):
                pass
            
            avg_confidence = np.mean(confidences) / 100.0 if confidences else 0.5
            
            logger.debug(f"OCR completed: {len(text)} chars, confidence: {avg_confidence:.2f}")
            return text, avg_confidence
            
        except Exception as e:
            logger.error(f"OCR failed with exception: {type(e).__name__}: {str(e)}", exc_info=True)
            return "", 0.0
    
    def _clean_text(self, text: str) -> str:
        """
        Clean and normalize extracted text
        
        Args:
            text: Raw extracted text
            
        Returns:
            Cleaned text
        """
        if not text:
            return ""
        
        # Remove excessive whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Remove special characters that are likely OCR errors
        # but keep important punctuation
        text = re.sub(r'[^\w\s\-.,/:@#₹$%&()\[\]{}]', '', text)
        
        # Fix common OCR errors
        replacements = {
            '|': 'I',
            '0': 'O',  # Context-dependent, might need more sophisticated logic
            '@': 'a',  # Only when not in email
        }
        
        # Apply replacements cautiously
        # (In production, use context-aware replacement)
        
        return text.strip()
    
    def extract_with_layout(self, image_path: str) -> Dict:
        """
        Extract text with layout information (positions, boxes)
        Useful for structured documents
        
        Args:
            image_path: Path to image
            
        Returns:
            Dictionary with text and layout information
        """
        try:
            image = self._load_image(image_path)
            if image is None:
                return {"text": "", "layout": [], "error": "Failed to load image"}
            
            processed_image = self._preprocess_image(image)
            
            # Get detailed layout data
            ocr_data = pytesseract.image_to_data(
                processed_image,
                lang=self.ocr_lang,
                config=self.ocr_config,
                output_type=pytesseract.Output.DICT
            )
            
            # Organize data by lines
            layout = []
            current_block = []
            prev_block_num = -1
            
            for i in range(len(ocr_data['text'])):
                if int(ocr_data['conf'][i]) > 30:  # Filter low confidence
                    block_num = ocr_data['block_num'][i]
                    
                    if block_num != prev_block_num and current_block:
                        layout.append({
                            'text': ' '.join(current_block),
                            'block_num': prev_block_num
                        })
                        current_block = []
                    
                    current_block.append(ocr_data['text'][i])
                    prev_block_num = block_num
            
            if current_block:
                layout.append({
                    'text': ' '.join(current_block),
                    'block_num': prev_block_num
                })
            
            full_text = ' '.join([block['text'] for block in layout])
            
            return {
                "text": self._clean_text(full_text),
                "layout": layout,
                "image_path": image_path
            }
            
        except Exception as e:
            logger.error(f"Error extracting layout: {str(e)}")
            return {"text": "", "layout": [], "error": str(e)}
