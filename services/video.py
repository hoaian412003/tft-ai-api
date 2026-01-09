from database import db
from model import Video
import os
import yt_dlp
from config import VIDEOS_DIR

class VideoService:
    """Service class for managing videos"""
    
    def __init__(self, video_id=None, url=None):
        """
        Initialize VideoService with either video_id or url
        
        Args:
            video_id (int): ID of the video
            url (str): URL of the video
        """
        if video_id:
            self.video = Video.query.get(video_id)
            if not self.video:
                self.video = VideoService.save_video_from_url(url)

        elif url:
            self.video = Video.query.filter_by(url=url).first()
            if not self.video:
                raise ValueError(f"Video with URL {url} not found")
        else:
            raise ValueError("Either video_id or url must be provided")
        
        self.video_id = self.video.id
        self.url = self.video.url
    
    @staticmethod
    def save_video_from_url(url, first_minutes=None):
        """Download and save video from YouTube URL using yt-dlp"""
        
        # Check if video already exists
        existing = Video.query.filter_by(url=url).first()
        if existing:
            print(f"Video already exists with ID: {existing.id}")
            return existing
        
        try:
            # Create video record first to get ID
            video = Video(
                url=url,
                title='Downloading...',
                filepath='',
                filesize=0,
                duration=0
            )
            db.session.add(video)
            db.session.commit()
            
            # Download directly to final path using video ID
            final_path = os.path.join(VIDEOS_DIR, f'{video.id}.mp4')
            
            ydl_opts = {
                'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/mp4',
                'outtmpl': final_path,
                'merge_output_format': 'mp4',
                'ignoreerrors': True,
            }
            
            # Add download range if first_minutes is specified
            if first_minutes:
                print(f"Note: Attempting to download first {first_minutes} minutes (requires ffmpeg)")
                ydl_opts['download_ranges'] = lambda info_dict, ydl: [{'start_time': 0, 'end_time': first_minutes * 60}]
                ydl_opts['force_keyframes_at_cuts'] = True
            
            # Download video using yt-dlp
            try:
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=True)
                    title = info.get('title', 'Unknown')
                    duration = info.get('duration', 0)
            
            except Exception as e:
                error_msg = str(e)
                # If partial download fails due to ffmpeg, try downloading full video
                if first_minutes and 'ffmpeg' in error_msg.lower():
                    print(f"Warning: Partial download requires ffmpeg. Downloading full video instead...")
                    ydl_opts.pop('download_ranges', None)
                    ydl_opts.pop('force_keyframes_at_cuts', None)
                    
                    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                        info = ydl.extract_info(url, download=True)
                        title = info.get('title', 'Unknown')
                        duration = info.get('duration', 0)
                else:
                    raise Exception(f"Download failed: {error_msg}")
            
            # Update video record with actual information
            filesize = os.path.getsize(final_path) if os.path.exists(final_path) else 0
            video.title = title
            video.filepath = final_path
            video.filesize = filesize
            video.duration = duration
            db.session.commit()
            
            print(f"Video downloaded successfully! ID: {video.id}, Title: {title}")
            return video
                
        except Exception as e:
            db.session.rollback()
            # Clean up partial file if exists
            if os.path.exists(final_path):
                os.remove(final_path)
            print(f"Download failed: {e}")
            raise Exception(f"Download failed: {e}")