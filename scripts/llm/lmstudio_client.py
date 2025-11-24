# script/llm/lmstudio_client.py
from __future__ import annotations

from typing import Optional, List
import json

from openai import OpenAI


class LMStudioClient:
    """
    Client for local LLMs (LMStudio, LocalAI, Ollama) compatible with OpenAI API.
    Implements the same interface as LLMClient.
    """

    def __init__(
        self,
        api_key: str = "dummy",
        base_url: str = "http://localhost:1234/v1",
        model: str = "openai/gpt-oss-120b",
        temperature: float = 0.7
    ):
        self.client = OpenAI(base_url=base_url, api_key=api_key)
        self.model = model
        self.default_temperature = temperature

    def prompt(self, system_prompt: str, user_prompt: str, temperature: float = 0.7) -> str:
        """
        Sends a prompt to the LLM and returns the response string.
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=temperature
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            print(f"Error querying LLM: {e}")
            return ""

    def prompt_json(self, system_prompt: str, user_prompt: str, temperature: float = 0.7) -> str:
        """
        Sends a prompt to the LLM and expects a JSON response.
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                # response_format={"type": "json_object"}, # Not supported by all local servers
                temperature=temperature
            )
            return response.choices[0].message.content or "{}"
        except Exception as e:
            print(f"Error querying LLM (JSON): {e}")
            return "{}"