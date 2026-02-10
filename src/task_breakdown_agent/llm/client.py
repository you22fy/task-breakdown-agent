import os

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel


class GeminiClient:
    MODEL = "gemini-2.5-flash"

    def __init__(self) -> None:
        load_dotenv()
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY が設定されていません (.envを確認してください)")
        self._client = genai.Client(api_key=api_key)

    def generate(
        self,
        prompt: str,
        system_instruction: str | None = None,
        response_schema: type[BaseModel] | None = None,
        temperature: float = 0.7,
    ) -> str:
        config = types.GenerateContentConfig(
            temperature=temperature,
        )
        if system_instruction:
            config.system_instruction = system_instruction
        if response_schema:
            config.response_mime_type = "application/json"
            config.response_schema = response_schema

        response = self._client.models.generate_content(
            model=self.MODEL,
            contents=prompt,
            config=config,
        )
        return response.text
