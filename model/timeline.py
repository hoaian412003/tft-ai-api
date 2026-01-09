from datetime import datetime
from database import db

class Timeline(db.Model):
    __tablename__ = 'timelines'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    video_id = db.Column(db.Integer, db.ForeignKey('videos.id'), nullable=False)
    frame_id = db.Column(db.Integer, db.ForeignKey('frames.id'), nullable=True)
    timestamp = db.Column(db.Integer, nullable=False)  # Time in seconds within the video
    description = db.Column(db.Text)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            'id': self.id,
            'video_id': self.video_id,
            'frame_id': self.frame_id,
            'timestamp': self.timestamp,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Timeline {self.id}: {self.event_type} at {self.timestamp}s>'
