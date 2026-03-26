from typing import List

from entities.image_record import ImageRecord
from use_cases.ports import ImageRepository


class GetUserImagesUseCase:
    def __init__(self, image_repo: ImageRepository) -> None:
        self._image_repo = image_repo

    def execute(self, telegram_user_id: int) -> List[ImageRecord]:
        return self._image_repo.get_by_user(telegram_user_id)
