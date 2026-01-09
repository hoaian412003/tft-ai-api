import re
import cv2
import os
import config
import pytesseract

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
        
    def read_round_number(self, debug_mode=False):
        """Read round number from the image using OCR"""
        
        # Implement OCR logic here to extract round number from self.image_data
        x1, y1, x2, y2 = config.IMAGE_AREA_CONFIG["round"].values()

        roi = self.image_data[y1:y2, x1:x2]
        gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)

        if debug_mode:
            cv2.imshow("Round Number ROI", gray)
            cv2.waitKey(0)

        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        text = pytesseract.image_to_string(thresh, config='--psm 6').strip()

        round_numbers = re.findall(r"\d-\d", text)
        if not round_numbers or len(round_numbers) == 0:
            return None
        return round_numbers[0]