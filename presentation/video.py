"""Video presentation controller - handles both HTTP routes and CLI commands"""

from presentation.base import controller, action, args
from presentation.dto.video import DownloadVideoDto
from services.video import VideoService
from database import db


@controller("video")
class VideoController:
    """Video controller for download and management"""
    
    @action("download", methods=['POST'])
    @args(DownloadVideoDto)
    def download(self, args: DownloadVideoDto):
        """Download a video from URL"""
        print(f"Downloading video from URL: {args.url}")
        
        # Use the video service to download
        video = VideoService.save_video_from_url(args.url)
        
        print(f"✓ Video downloaded successfully!")
        print(f"  - ID: {video.id}")
        print(f"  - Title: {video.title}")
        print(f"  - Duration: {video.duration}s")
        print(f"  - File: {video.filepath}")
        
        return video.to_dict()
