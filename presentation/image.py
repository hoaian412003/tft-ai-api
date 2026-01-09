"""Image presentation controller - handles both HTTP routes and CLI commands"""

from config import IMAGE_AREA_CONFIG
from presentation.base import controller, action, args
from presentation.dto.image import ImageToolsDto
import cv2
import os
from services import ImageService
from services.image_config_service import ImageConfigService


@controller("image")
class ImageController:
    """Image controller for tools and processing"""
    
    def __init__(self):
        self.image_config_service = ImageConfigService()
    
    @action("tools", methods=['GET'])
    @args(ImageToolsDto)
    def tools(self, args: ImageToolsDto):
        """Interactive tool to draw rectangles and get coordinates"""
        print(f"Opening image tools for: {args.image_path}")
        
        if not os.path.exists(args.image_path):
            raise FileNotFoundError(f"Image file not found: {args.image_path}")
        
        # Load image
        image = cv2.imread(args.image_path)
        if image is None:
            raise ValueError(f"Failed to load image from: {args.image_path}")
        
        clone = image.copy()
        rectangles = []
        
        # Mouse callback variables
        drawing = False
        start_point = None
        current_rect = None
        
        def mouse_callback(event, x, y, flags, param):
            nonlocal drawing, start_point, current_rect, image
            
            if event == cv2.EVENT_LBUTTONDOWN:
                drawing = True
                start_point = (x, y)
                current_rect = None
                
            elif event == cv2.EVENT_MOUSEMOVE:
                if drawing:
                    image = clone.copy()
                    # Draw all previous rectangles
                    for rect in rectangles:
                        cv2.rectangle(image, rect['pt1'], rect['pt2'], (0, 255, 0), 2)
                    # Draw current rectangle
                    cv2.rectangle(image, start_point, (x, y), (255, 0, 0), 2)
                    cv2.imshow('Image Tools', image)
                    
            elif event == cv2.EVENT_LBUTTONUP:
                drawing = False
                end_point = (x, y)
                
                # Calculate coordinates
                x1, y1 = start_point
                x2, y2 = end_point
                
                # Ensure x1 < x2 and y1 < y2
                if x1 > x2:
                    x1, x2 = x2, x1
                if y1 > y2:
                    y1, y2 = y2, y1
                
                rect_data = {
                    'pt1': (x1, y1),
                    'pt2': (x2, y2),
                    'x1': x1,
                    'y1': y1,
                    'x2': x2,
                    'y2': y2,
                    'width': x2 - x1,
                    'height': y2 - y1
                }
                rectangles.append(rect_data)
                
                # Print coordinates
                print(f"\nRectangle #{len(rectangles)}:")
                print(f"  Coordinates: x1={x1}, y1={y1}, x2={x2}, y2={y2}")
                print(f"  Size: {rect_data['width']}x{rect_data['height']}")
                print(f"  Config format: {{'x1': {x1}, 'y1': {y1}, 'x2': {x2}, 'y2': {y2}}}")
                
                # Draw final rectangle
                image = clone.copy()
                for rect in rectangles:
                    cv2.rectangle(image, rect['pt1'], rect['pt2'], (0, 255, 0), 2)
                    # Add label
                    label = f"#{rectangles.index(rect) + 1}"
                    cv2.putText(image, label, rect['pt1'], cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                cv2.imshow('Image Tools', image)
        
        # Create window and set mouse callback
        cv2.namedWindow('Image Tools')
        cv2.setMouseCallback('Image Tools', mouse_callback)
        cv2.imshow('Image Tools', image)
        
        print("\n=== Image Tools ===")
        print("Instructions:")
        print("  - Click and drag to draw rectangles")
        print("  - Press 'r' to reset all rectangles")
        print("  - Press 'q' or ESC to quit")
        print("  - Press 's' to save current rectangles")
        print("==================\n")
        
        while True:
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q') or key == 27:  # q or ESC
                break
            elif key == ord('r'):  # Reset
                rectangles = []
                image = clone.copy()
                cv2.imshow('Image Tools', image)
                print("All rectangles cleared")
            elif key == ord('s'):  # Save/Show all coordinates
                print("\n=== All Rectangles ===")
                for i, rect in enumerate(rectangles, 1):
                    print(f"Rectangle #{i}: x1={rect['x1']}, y1={rect['y1']}, x2={rect['x2']}, y2={rect['y2']}")
                print("=====================\n")
        
        cv2.destroyAllWindows()
        
        print(f"\n✓ Captured {len(rectangles)} rectangle(s)")
        
        return {'rectangles': rectangles, 'total': len(rectangles)}
    
    @action("get_metadata", methods=['GET'])
    @args(ImageToolsDto)
    def get_metadata(self, args: ImageToolsDto):
        image = ImageService(args.image_path)
        round_number = image.read_round_number(debug_mode=True)
        return {'round_number': round_number}
    
    @action("get_configs", methods=['GET'])
    def get_configs(self):
        """Get all image area configurations from database"""
        configs = self.image_config_service.get_all_configs()
        return {'configs': configs, 'total': len(configs)}
