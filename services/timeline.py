from database import db
from model import Timeline, Video, Frame

class TimelineService:
    """Service class for managing timeline events for a video"""
    
    def __init__(self, video_id=None, video=None):
        """
        Initialize TimelineService with either video_id or video object
        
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
    
    def extract_timelines(self):
        """Extract timeline events for the video from the database"""
        timlines = []
        current_round = None

        # Query frames directly with order_by instead of using relationship
        from model import Frame
        frames = Frame.query.filter_by(video_id=self.video_id).order_by(Frame.timestamp).all()

        for frame in frames:
            if frame.round_number != current_round and frame.round_number is not None:
                if current_round is not None:
                    last_second_event = Timeline(
                        video_id=self.video_id,
                        frame_id=frame.id,
                        timestamp=frame.timestamp,
                        description=f"Last second on round {current_round}"
                    )
                    db.session.add(last_second_event)
                    timlines.append(last_second_event)
                
                current_round = frame.round_number
                
                if current_round is not None:
                    new_round_started_event = Timeline(
                        video_id=self.video_id,
                        frame_id=frame.id,
                        timestamp=frame.timestamp,
                        description=f"New round started: {current_round}"
                    )
                    db.session.add(new_round_started_event)
                    timlines.append(new_round_started_event)

        return timlines