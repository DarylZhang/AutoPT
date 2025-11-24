import os
from typing import Optional
from openai import OpenAI

class OpenAIClient:
    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4-turbo-preview"):
        self.client = OpenAI(api_key=api_key or os.getenv("OPENAI_API_KEY"))
        self.model = model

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
        Forces JSON mode if supported by the model/provider.
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                temperature=temperature
            )
            return response.choices[0].message.content or "{}"
        except Exception as e:
            print(f"Error querying LLM (JSON): {e}")
            return "{}"
