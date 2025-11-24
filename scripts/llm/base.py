from typing import Protocol

class LLMClient(Protocol):
    """
    Interface for LLM clients.
    """
    def prompt(self, system_prompt: str, user_prompt: str, temperature: float = 0.7) -> str:
        ...

    def prompt_json(self, system_prompt: str, user_prompt: str, temperature: float = 0.7) -> str:
        ...