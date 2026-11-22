from __future__ import annotations

from google import genai
from google.genai import types

from src.ai.base_client import CodeGeneratorClient
from src.ai.error_utils import redact_error

# Later this can be swapped for a multi-file generator.
class GeminiSingleHtmlGenerator(CodeGeneratorClient):
    """Generates a single self-contained HTML/CSS/JS file from a sketch (PoC)."""

    def __init__(
        self,
        api_key: str,
        model_name: str = "gemini-3.8-flash",  # Should come from app settings
        base_system_prompt: str = "",
    ) -> None:
        self._api_key = api_key
        self._client = genai.Client(api_key=api_key)
        self._model_name = model_name
        # Kept strictly server-side so st.secrets system prompts never reach the UI.
        self._base_system_prompt = base_system_prompt

    def generate_from_sketch(
        self,
        image_bytes: bytes,
        image_mime: str,
        description: str,
        system_prompt: str,
    ) -> str:
        image_part = types.Part.from_bytes(data=image_bytes, mime_type=image_mime)
        text_part = description.strip() or "Generate a web app from this sketch."
        instruction = "\n\n".join(
            p.strip() for p in (self._base_system_prompt, system_prompt) if p and p.strip()
        )
        config = (
            types.GenerateContentConfig(system_instruction=instruction)
            if instruction
            else None
        )

        try:
            response = self._client.models.generate_content(
                model=self._model_name,
                contents=[image_part, text_part],
                config=config,
            )
        except Exception as exc:
            raise RuntimeError(redact_error(exc, self._api_key)) from None

        return self._strip_markdown_fences(response.text or "")

    @staticmethod
    def _strip_markdown_fences(raw: str) -> str:
        text = raw.strip()
        if not text.startswith("```"):
            return text
        lines = text.splitlines()
        end = -1 if lines[-1].strip() == "```" else len(lines)
        return "\n".join(lines[1:end]).strip()
