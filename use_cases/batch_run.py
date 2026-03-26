from typing import List

from entities.agent_config import AgentConfig
from entities.run_result import RunResult
from use_cases.ports import LLMGateway
from use_cases.single_run import SingleRunUseCase


class BatchRunUseCase:
    def __init__(self, llm_gateway: LLMGateway) -> None:
        self._single_run = SingleRunUseCase(llm_gateway)

    def execute(self, prompts: List[str], config: AgentConfig) -> List[RunResult]:
        return [self._single_run.execute(prompt, config) for prompt in prompts]
