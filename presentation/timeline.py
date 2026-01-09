"""Timeline presentation controller - handles both HTTP routes and CLI commands"""

from presentation.base import controller, action, args
from presentation.dto.timeline import ExtractTimelineDto
from services.timeline import TimelineService
from model import Video, Timeline
from database import db


@controller("timeline")
class TimelineController:
    """Timeline controller for extraction and processing"""
    
    @action("extract", methods=['POST'])
    @args(ExtractTimelineDto)
    def extract(self, args: ExtractTimelineDto):
        """Extract timeline events for a video"""
        print(f"Extracting timeline for video ID: {args.video_id}")
        
        video = Video.query.get(args.video_id)
        if not video:
            raise ValueError(f"Video with ID {args.video_id} not found")
        
        # Use the timeline service to extract events
        timeline_service = TimelineService(video=video)
        timelines = timeline_service.extract_timelines()
        
        # Commit the changes
        db.session.commit()
        
        print(f"✓ Extracted {len(timelines)} timeline events for video ID {args.video_id}")
        
        # Return timeline data
        timeline_list = []
        for timeline in timelines:
            timeline_list.append(timeline.to_dict())
        
        return timeline_list
    
    @action("clear", methods=['DELETE'])
    def clear(self):
        """Clear all timeline events from the database"""
        print("Clearing all timeline events from database...")
        
        count = Timeline.query.count()
        Timeline.query.delete()
        db.session.commit()
        
        print(f"✓ Deleted {count} timeline events from database")
        
        return {"deleted": count}
