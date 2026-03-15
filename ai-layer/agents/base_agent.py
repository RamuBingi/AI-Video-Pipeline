from abc import ABC, abstractmethod


class AgentError(Exception):
    pass


class BaseAgent(ABC):
    """Standard interface for all pipeline agents."""

    def __init__(self, config: dict):
        self.config = config

    @abstractmethod
    def run(self, input_data: dict) -> dict:
        """
        Execute agent logic.
        Returns output dict (merged into pipeline context) or raises AgentError.
        """
        raise NotImplementedError
