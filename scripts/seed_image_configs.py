"""Seed default image area configurations from IMAGE_AREA_CONFIG"""

from config import IMAGE_AREA_CONFIG
from model.image_area_config import ImageAreaConfig, Base
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os

# Configure your database URL
DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///tft_ai.db')

def seed_image_configs():
    """Populate database with default IMAGE_AREA_CONFIG values"""
    engine = create_engine(DATABASE_URL)
    Base.metadata.create_all(engine)
    
    Session = sessionmaker(bind=engine)
    session = Session()
    
    try:
        # Check if configs already exist
        existing_count = session.query(ImageAreaConfig).count()
        if existing_count > 0:
            print(f"Database already has {existing_count} image area configs. Skipping seed.")
            return
        
        # Seed from IMAGE_AREA_CONFIG
        for name, coords in IMAGE_AREA_CONFIG.items():
            config = ImageAreaConfig(
                name=name,
                description=f"Default area configuration for {name}",
                coordinates=coords,
                is_active=True
            )
            session.add(config)
            print(f"Added config: {name} -> {coords}")
        
        session.commit()
        print(f"\n✓ Successfully seeded {len(IMAGE_AREA_CONFIG)} image area configurations")
        
    except Exception as e:
        session.rollback()
        print(f"Error seeding configs: {e}")
        raise
    finally:
        session.close()

if __name__ == '__main__':
    seed_image_configs()
