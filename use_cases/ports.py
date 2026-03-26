from abc import ABC, abstractmethod
from typing import List, Optional

from entities.agent_config import AgentConfig
from entities.image_record import ImageRecord
from entities.message import Message


class LLMGateway(ABC):
    @abstractmethod
    def complete(self, messages: List[Message], config: AgentConfig) -> str:
        ...

    @property
    @abstractmethod
    def provider_name(self) -> str:
        ...

    @property
    @abstractmethod
    def model_name(self) -> str:
        ...


class ConfigLoader(ABC):
    @abstractmethod
    def load_agent_config(self) -> AgentConfig:
        ...


class ImagesLoader(ABC):
    @abstractmethod
    def load_images(self) -> List[str]:
        ...


class ImageRepository(ABC):
    @abstractmethod
    def save(self, record: ImageRecord) -> ImageRecord:
        ...

    @abstractmethod
    def get_by_user(self, telegram_user_id: int) -> List[ImageRecord]:
        ...

    @abstractmethod
    def get_by_id(self, record_id: int) -> Optional[ImageRecord]:
        ...
