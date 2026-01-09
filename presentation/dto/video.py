from dataclasses import dataclass
from presentation.dto.base import BaseDTO
from presentation.base import query_param


@dataclass
class DownloadVideoDto(BaseDTO):
    """DTO for downloading a video from URL"""
    url: str = query_param()
