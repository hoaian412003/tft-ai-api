from dataclasses import dataclass
from typing import Optional
from presentation.dto.base import BaseDTO
from presentation.base import path_param, query_param


@dataclass
class ReadFrameDto(BaseDTO):
    """DTO for reading frames - video_id comes from path parameter"""
    video_id: int = path_param()


@dataclass
class ExtractFrameDto(BaseDTO):
    """DTO for extracting frames from a video - video_id comes from path parameter"""
    video_id: int = path_param()
    limit: Optional[int] = query_param()
