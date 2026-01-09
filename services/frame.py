from database import db
from model import Video, Frame
from config import FRAMES_DIR
import cv2
from services.image import ImageService

class FrameService:
    """Service class for managing and extracting frames from a video"""
    
    def __init__(self, video_id=None, video=None):
        """
        Initialize FrameService with either video_id or video object
        
        Args:
            video_id (int): ID of the video
            video (Video): Video model instance
        """
        if video:
            self.video = video
            self.video_id = video.id
        elif video_id:
            self.video_id = video_id
            self.video = Video.query.get(video_id)
            if not self.video:
                raise ValueError(f"Video with ID {video_id} not found")
        else:
            raise ValueError("Either video_id or video must be provided")
        
        self.videoData = self.video.load()
    
    def extract_frames(self, interval=1, save_images=True, output_dir=FRAMES_DIR, limit=None):
        """
        Extract frames from the video at specified interval
        
        Args:
            interval (int): Extract one frame every N seconds (default: 1)
            save_images (bool): Whether to save frame images to disk
            output_dir (str): Directory to save frame images
            limit (int): Maximum number of frames to extract (None for infinite)
            
        Returns:
            list: List of created frame records as dictionaries
        """
        import os
        
        if not os.path.exists(self.video.filepath):
            raise FileNotFoundError(f"Video file not found: {self.video.filepath}")
        
        # Create output directory if needed
        if save_images:
            os.makedirs(output_dir, exist_ok=True)
        
        # Open video file
        cap = cv2.VideoCapture(self.video.filepath)
        video_fps = cap.get(cv2.CAP_PROP_FPS)
        
        frames_created = []
        frame_count = 0
        saved_count = 0
        
        # Calculate frame interval (how many frames to skip)
        frame_interval = int(video_fps * interval)
        
        try:
            while True:
                ret, frame_image = cap.read()
                if not ret:
                    break
                
                # Extract frame at intervals
                if frame_count % frame_interval == 0:
                    # Check if we've reached the limit
                    if limit is not None and saved_count >= limit:
                        break
                    
                    timestamp = frame_count / video_fps
                    image_path = None
                    
                    # Save frame image if requested
                    if save_images:
                        image_filename = f"frame_{self.video_id}_{saved_count:06d}.jpg"
                        image_path = os.path.join(output_dir, image_filename)
                        cv2.imwrite(image_path, frame_image)
                    
                    image_service = ImageService(image_path)
                    round_number = image_service.read_round_number(debug_mode=False)
                    
                    # Create frame record
                    frame_record = Frame(
                        video_id=self.video_id,
                        frame_number=frame_count,
                        timestamp=round(timestamp, 2),
                        image_path=image_path,
                        round_number=round_number
                    )
                    db.session.add(frame_record)
                    frames_created.append(frame_record)
                    saved_count += 1
                
                frame_count += 1
            
            db.session.commit()
            return [frame.to_dict() for frame in frames_created]
            
        except Exception as e:
            db.session.rollback()
            raise Exception(f"Frame extraction failed: {e}")
        finally:
            cap.release()