from datetime import datetime

from entities.agent_config import AgentConfig
from entities.image_record import ImageRecord
from use_cases.ports import ImageRepository, LLMGateway
from use_cases.single_run import SingleRunUseCase


class AnalyzeAndSaveUseCase:
    def __init__(self, llm_gateway: LLMGateway, image_repo: ImageRepository, agent_config: AgentConfig) -> None:
        self._single_run = SingleRunUseCase(llm_gateway)
        self._image_repo = image_repo
        self._config = agent_config

    def execute(self, telegram_user_id: int, telegram_file_id: str, image_path: str) -> ImageRecord:
        result = self._single_run.execute(image_path, self._config)
        response_text = result.response if result.success else f"Analysis failed: {result.error}"
        record = ImageRecord(
            telegram_user_id=telegram_user_id,
            telegram_file_id=telegram_file_id,
            image_path=image_path,
            response=response_text,
            created_at=datetime.utcnow(),
        )
        return self._image_repo.save(record)
