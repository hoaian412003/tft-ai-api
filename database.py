from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def init_db(app):
    """Initialize the database with the Flask app"""
    db.init_app(app)
    
    with app.app_context():
        # Import all models to ensure they're registered
        from model import Video, Timeline, Frame
        
        # Create all tables
        db.create_all()
        print("✓ Database tables created successfully")
