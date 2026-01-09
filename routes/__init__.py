from flask import Blueprint

# Import blueprints
from .videos import videos_bp

# Export all blueprints
__all__ = ['videos_bp']
