import json
import os
from typing import List

from dotenv import load_dotenv

from entities.agent_config import AgentConfig
from use_cases.ports import ConfigLoader, ImagesLoader


class JsonConfigLoader(ConfigLoader):
    def __init__(self, path: str) -> None:
        self._path = path

    def load_agent_config(self) -> AgentConfig:
        with open(self._path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return AgentConfig(
            agent_name=data["agent_name"],
            system_prompt=data["system_prompt"],
            max_tokens=data.get("max_tokens", 1024),
            temperature=data.get("temperature", 0.7),
            images=data.get("images", []),
        )


class FileImagesLoader(ImagesLoader):
    def __init__(self, path: str) -> None:
        self._path = path

    def load_images(self) -> List[str]:
        with open(self._path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, list):
            raise ValueError(f"Images file must contain a JSON array, got {type(data).__name__}")
        return [str(item) for item in data]


class EnvLLMConfig:
    def __init__(self, env_path: str = ".env") -> None:
        load_dotenv(env_path)

    def get_provider(self) -> str:
        provider = os.getenv("LLM_PROVIDER", "").strip().lower()
        if not provider:
            raise EnvironmentError("LLM_PROVIDER is not set in .env")
        return provider

    def get_openai_kwargs(self) -> dict:
        api_key = os.getenv("OPENAI_API_KEY", "")
        if not api_key:
            raise EnvironmentError("OPENAI_API_KEY is not set in .env")
        return {
            "api_key": api_key,
            "model": os.getenv("OPENAI_MODEL", "gpt-4o"),
        }

    def get_anthropic_kwargs(self) -> dict:
        api_key = os.getenv("ANTHROPIC_API_KEY", "")
        if not api_key:
            raise EnvironmentError("ANTHROPIC_API_KEY is not set in .env")
        return {
            "api_key": api_key,
            "model": os.getenv("ANTHROPIC_MODEL", "claude-opus-4-5"),
        }

    def get_telegram_token(self) -> str:
        token = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
        if not token:
            raise EnvironmentError("TELEGRAM_BOT_TOKEN is not set in .env")
        return token

    def get_database_url(self) -> str:
        url = os.getenv("DATABASE_URL", "").strip()
        if not url:
            raise EnvironmentError("DATABASE_URL is not set in .env")
        return url
