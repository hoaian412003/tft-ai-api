"""ImageAreaConfig model for storing image area coordinates"""

from sqlalchemy import Column, Integer, String, JSON, Boolean
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()

class ImageAreaConfig(Base):
    __tablename__ = 'image_area_configs'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(String(255))
    coordinates = Column(JSON, nullable=False)  # Stores {'x1': int, 'y1': int, 'x2': int, 'y2': int}
    is_active = Column(Boolean, default=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'coordinates': self.coordinates,
            'is_active': self.is_active
        }
