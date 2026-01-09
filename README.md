# TFT AI API - YouTube Video Downloader

Fast Flask API for downloading and serving YouTube videos with SQLite storage.

## Features

- 📥 Download videos from YouTube URLs
- 🎬 Serve videos to clients
- ⚡ SQLite database for fast storage
- 🔄 Automatic duplicate detection

## Installation

```bash
pip install -r requirements.txt
```

## Running the API

```bash
python app.py
```

The API will start on `http://localhost:5000`

## API Endpoints

### Download Video
```bash
POST /api/v1/videos/download
Content-Type: application/json

{
  "url": "https://www.youtube.com/watch?v=VIDEO_ID"
}
```

Response:
```json
{
  "success": true,
  "video_id": "abc123def456",
  "title": "Video Title",
  "duration": 180,
  "filesize": 1024000
}
```

### Serve Video
```bash
GET /api/v1/videos/{video_id}
```

Returns the video file as `video/mp4`

### Health Check
```bash
GET /health
```

## Example Usage

```bash
# Download a video
curl -X POST http://localhost:5000/api/v1/videos/download \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}'

# Watch the video (use video_id from download response)
curl http://localhost:5000/api/v1/videos/abc123def456 --output video.mp4
```

## Project Structure

```
tft-ai-api/
├── app.py              # Main Flask application
├── config.py           # Configuration settings
├── database.py         # Database operations
├── services.py         # Business logic
├── requirements.txt    # Python dependencies
├── videos.db          # SQLite database (auto-created)
└── downloads/         # Downloaded videos (auto-created)
```
