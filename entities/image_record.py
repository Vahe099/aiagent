from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class ImageRecord:
    telegram_user_id: int
    telegram_file_id: str
    image_path: str
    response: str
    created_at: datetime
    id: Optional[int] = None
