import re
import cv2
import os
import config
from paddleocr import PaddleOCR

class ImageService:
    """Service class for managing and processing images"""
    
    def __init__(self, image_path):
        """
        Initialize ImageService with image path
        
        Args:
            image_path (str): Path to the image file
        """
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image file not found: {image_path}")
        
        self.image_path = image_path
        self.image_data = cv2.imread(image_path)
        
        if self.image_data is None:
            raise ValueError(f"Failed to load image from: {image_path}")
        
        # Initialize PaddleOCR (use_angle_cls=True for rotated text, lang='en' for English)
        self.ocr = PaddleOCR(use_angle_cls=False, lang='en', show_log=False)
    
    # Old version
    def read_round_number(self, debug_mode=False):
        """Read round number from the image using OCR"""
        
        # Implement OCR logic here to extract round number from self.image_data
        x1, y1, x2, y2 = config.IMAGE_AREA_CONFIG["round"].values()

        roi = self.image_data[y1:y2, x1:x2]
        
        # Save original ROI for debugging
        cv2.imwrite(os.path.join(config.FRAMES_DIR, 'debug_round_original.jpg'), roi)

        if debug_mode:
            cv2.imshow("Round Number ROI", roi)
            cv2.waitKey(0)

        # Use PaddleOCR to extract text
        result = self.ocr.ocr(roi, cls=False)
        
        if result and result[0]:
            # Extract all detected text
            for line in result[0]:
                text = line[1][0]  # Get the text part
                confidence = line[1][1]  # Get confidence score
                print(f"Round OCR: '{text}' (confidence: {confidence:.2f})")
                
                # Look for round number pattern (e.g., "2-1")
                round_numbers = re.findall(r"\d-\d", text)
                if round_numbers and len(round_numbers) > 0:
                    print(f"✓ Found round: {round_numbers[0]}")
                    return round_numbers[0]
        
        print("✗ No round number found")
        return None
    
    # Read meta_data
    def read_meta_data(self, debug_mode=False):
        """Read meta data from the image using OCR"""
    
        results = {}

        image = self.image_data

        for area_name, area_config in config.IMAGE_AREA_CONFIG.items():
            # Implement OCR logic here to extract meta data from self.image_data
            x1, y1, x2, y2, pattern = area_config['x1'], area_config['y1'], area_config['x2'], area_config['y2'], area_config['pattern']

            roi = image[y1:y2, x1:x2]
            
            # Save original ROI for debugging
            cv2.imwrite(os.path.join(config.FRAMES_DIR, f'debug_{area_name}_original.jpg'), roi)

            if debug_mode:
                cv2.imshow(f"{area_name} ROI", roi)
                cv2.waitKey(0)

            # Use PaddleOCR to extract text
            result = self.ocr.ocr(roi, cls=False)
            
            found_text = None
            if result and result[0]:
                # Extract all detected text
                for line in result[0]:
                    text = line[1][0]  # Get the text part
                    confidence = line[1][1]  # Get confidence score
                    print(f"{area_name} OCR: '{text}' (confidence: {confidence:.2f})")
                    
                    # Look for pattern match
                    matches = re.findall(pattern, text)
                    if matches and len(matches) > 0:
                        found_text = matches[0]
                        print(f"✓ Found {area_name}: {found_text}")
                        break
            
            if not found_text:
                print(f"✗ No {area_name} found")
            
            results[area_name] = found_text
        
        return results