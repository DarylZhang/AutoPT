from typing import Optional
from scripts.llm.base import LLMClient
from scripts.llm.openai_client import OpenAIClient
from scripts.llm.lmstudio_client import LMStudioClient

class LLMFactory:
    @staticmethod
    def create_client(provider: str = "openai", **kwargs) -> LLMClient:
        if provider == "openai":
            return OpenAIClient(
                api_key=kwargs.get("api_key"),
                model=kwargs.get("model", "gpt-4-turbo-preview")
            )
        elif provider == "lmstudio":
            return LMStudioClient(
                base_url=kwargs.get("base_url", "http://localhost:1234/v1"),
                model=kwargs.get("model", "openai/gpt-oss-120b"),
                temperature=kwargs.get("temperature", 0.7)
            )
        else:
            raise ValueError(f"Unknown provider: {provider}")
