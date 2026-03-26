from entities.agent_config import AgentConfig
from entities.message import Message, MessageRole
from entities.run_result import RunResult
from use_cases.ports import LLMGateway


class SingleRunUseCase:
    def __init__(self, llm_gateway: LLMGateway) -> None:
        self._gateway = llm_gateway

    def execute(self, user_prompt: str, config: AgentConfig) -> RunResult:
        try:
            messages = [
                Message(role=MessageRole.SYSTEM, content=config.system_prompt),
                Message(role=MessageRole.USER, content=user_prompt),
            ]
            response = self._gateway.complete(messages, config)
            return RunResult(
                prompt=user_prompt,
                response=response,
                provider=self._gateway.provider_name,
                model=self._gateway.model_name,
                success=True,
            )
        except Exception as exc:
            return RunResult(
                prompt=user_prompt,
                response="",
                provider=self._gateway.provider_name,
                model=self._gateway.model_name,
                success=False,
                error=str(exc),
            )
