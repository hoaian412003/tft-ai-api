import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, 'videos.db')
VIDEOS_DIR = os.path.join(BASE_DIR, 'downloads')
FRAMES_DIR = os.path.join(BASE_DIR, 'output/frames')

IMAGE_AREA_CONFIG = {
    "round": {
        'x1': 822,
        'y1': 12,
        'x2': 860,
        'y2': 31,
        "pattern": r"\d-\d"
    },
    "gold": {
        'x1': 888,
        'y1': 868,
        'x2': 1034,
        'y2': 918,
        'pattern': r"\d"
    },
}

# SQLAlchemy configuration
SQLALCHEMY_DATABASE_URI = f'sqlite:///{DATABASE_PATH}'
SQLALCHEMY_TRACK_MODIFICATIONS = False

# Create downloads directory if it doesn't exist
os.makedirs(VIDEOS_DIR, exist_ok=True)

# Create frames directory if it doesn't exist
os.makedirs(FRAMES_DIR, exist_ok=True)
