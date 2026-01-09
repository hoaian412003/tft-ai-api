"""Frame presentation controller - handles both HTTP routes and CLI commands"""

from presentation.base import controller, action, args
from presentation.dto.frame import ReadFrameDto, ExtractFrameDto
from services.frame import FrameService
from model import Video, Frame
from database import db
from app import app


@controller("frame")
class FrameController:
    """Frame controller for extraction and processing"""
    
    @action("extract", methods=['POST'])
    @args(ExtractFrameDto)
    def extract(self, args: ExtractFrameDto):
        """Extract frames from a video"""
        limit_msg = f" (limit: {args.limit})" if args.limit else " (no limit)"
        print(f"Extracting frames for video ID: {args.video_id}{limit_msg}")
        
        video = Video.query.get(args.video_id)
        if not video:
            raise ValueError(f"Video with ID {args.video_id} not found")
        
        # Use the frame service to extract frames
        frame_service = FrameService(video=video)
        frames = frame_service.extract_frames(interval=1, save_images=True, limit=args.limit)
        
        print(f"✓ Extracted {len(frames)} frames for video ID {args.video_id}")
        
        return frames
    
    @action("clear", methods=['DELETE'])
    def clear(self):
        """Clear all frames from the database"""
        print("Clearing all frames from database...")
        
        count = Frame.query.count()
        Frame.query.delete()
        db.session.commit()
        
        print(f"✓ Deleted {count} frames from database")
        
        return {"deleted": count}
    
    @action("read", methods=['GET'])
    @args(ReadFrameDto)
    def read(self, args: ReadFrameDto):
        """Read frames for a video from the database"""
        # args is already created and validated by middleware!
        print(f"Reading frames for video ID: {args.video_id}")
        
        video = Video.query.get(args.video_id)
        if not video:
            raise ValueError(f"Video with ID {args.video_id} not found")
        
        # Query frames directly with order_by
        frames = Frame.query.filter_by(video_id=args.video_id).order_by(Frame.timestamp).all()
        
        frame_list = []
        for frame in frames:
            frame_list.append(frame.to_dict())
        
        return frame_list