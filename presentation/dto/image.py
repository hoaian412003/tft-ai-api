from dataclasses import dataclass
from presentation.dto.base import BaseDTO
from presentation.base import query_param


@dataclass
class ImageToolsDto(BaseDTO):
    """DTO for image tools - interactive rectangle drawing"""
    image_path: str = query_param()

