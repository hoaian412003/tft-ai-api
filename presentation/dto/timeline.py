from dataclasses import dataclass
from presentation.dto.base import BaseDTO
from presentation.base import path_param


@dataclass
class ExtractTimelineDto(BaseDTO):
    """DTO for extracting timeline - video_id comes from path parameter"""
    video_id: int = path_param()
