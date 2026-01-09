from datetime import datetime
from database import db
import cv2

class Video(db.Model):
    __tablename__ = 'videos'
    
    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    url = db.Column(db.String(500), unique=True, nullable=False)
    title = db.Column(db.String(200))
    filepath = db.Column(db.String(500), nullable=False)
    filesize = db.Column(db.Integer)
    duration = db.Column(db.Integer)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationships
    timelines = db.relationship('Timeline', backref='video', lazy=True, cascade='all, delete-orphan')
    frames = db.relationship('Frame', backref='video', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            'id': self.id,
            'url': self.url,
            'title': self.title,
            'filepath': self.filepath,
            'filesize': self.filesize,
            'duration': self.duration,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<Video {self.id}: {self.title}>'
    
    def load(self):
        """Load video data from the path with open cv"""
        return cv2.VideoCapture(self.filepath)
        
