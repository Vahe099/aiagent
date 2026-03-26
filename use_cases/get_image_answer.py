from typing import Optional

from entities.image_record import ImageRecord
from use_cases.ports import ImageRepository


class GetImageAnswerUseCase:
    def __init__(self, image_repo: ImageRepository) -> None:
        self._image_repo = image_repo

    def execute(self, record_id: int) -> Optional[ImageRecord]:
        return self._image_repo.get_by_id(record_id)
