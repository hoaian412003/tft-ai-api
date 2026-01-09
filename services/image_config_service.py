"""Service for managing image area configurations from database"""

from models.image_area_config import ImageAreaConfig
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from typing import Dict, Optional
import os

class ImageConfigService:
    _instance = None
    _session_factory = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///tft_ai.db')
            engine = create_engine(DATABASE_URL)
            cls._session_factory = scoped_session(sessionmaker(bind=engine))
        return cls._instance
    
    def get_config(self, name: str) -> Optional[Dict]:
        """Get image area configuration by name"""
        session = self._session_factory()
        try:
            config = session.query(ImageAreaConfig).filter_by(
                name=name, 
                is_active=True
            ).first()
            return config.coordinates if config else None
        finally:
            session.close()
    
    def get_all_configs(self) -> Dict[str, Dict]:
        """Get all active image area configurations as a dictionary"""
        session = self._session_factory()
        try:
            configs = session.query(ImageAreaConfig).filter_by(is_active=True).all()
            return {config.name: config.coordinates for config in configs}
        finally:
            session.close()
    
    def update_config(self, name: str, coordinates: Dict) -> bool:
        """Update or create image area configuration"""
        session = self._session_factory()
        try:
            config = session.query(ImageAreaConfig).filter_by(name=name).first()
            if config:
                config.coordinates = coordinates
            else:
                config = ImageAreaConfig(
                    name=name,
                    coordinates=coordinates,
                    is_active=True
                )
                session.add(config)
            session.commit()
            return True
        except Exception as e:
            session.rollback()
            raise e
        finally:
            session.close()
