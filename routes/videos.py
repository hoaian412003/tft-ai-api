from flask import Blueprint, request, jsonify, send_file
# from services import download_video, get_video
import os

videos_bp = Blueprint('videos', __name__, url_prefix='/api/v1/videos')

@videos_bp.route('/download', methods=['POST'])
def download():
    """Download video from YouTube URL"""
    try:
        data = request.get_json()
        if not data or 'url' not in data:
            return jsonify({'error': 'URL is required'}), 400
        
        url = data['url']
        video_info = download_video(url)
        
        return jsonify({
            'success': True,
            'video_id': video_info['id'],
            'title': video_info['title'],
            'duration': video_info['duration'],
            'filesize': video_info['filesize']
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@videos_bp.route('/<video_id>', methods=['GET'])
def serve_video(video_id):
    """Serve video file to client"""
    try:
        video_info = get_video(video_id)
        
        if not video_info:
            return jsonify({'error': 'Video not found'}), 404
        
        filepath = video_info['filepath']
        
        if not os.path.exists(filepath):
            return jsonify({'error': 'Video file not found'}), 404
        
        print("File path:", filepath)
        
        return send_file(
            filepath,
            mimetype='video/mp4',
            as_attachment=False,
            download_name=f"{video_info['title']}.mp4"
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
