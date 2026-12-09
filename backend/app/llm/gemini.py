"""Google Gemini LLM adapter using google-genai native tool calling & multimodal."""

import uuid
from typing import Any

from google import genai
from google.genai import types

from app.config import get_settings
from app.llm.base import BaseLLM, LLMResponse, ToolCallRequest


class GeminiLLM(BaseLLM):
    """Gemini adapter supporting text, audio, images, and native function calling."""

    def __init__(self, api_key: str | None = None) -> None:
        settings = get_settings()
        key = api_key or settings.llm_api_key
        if not key:
            raise ValueError("LLM_API_KEY is required for GeminiLLM.")
        self._client = genai.Client(api_key=key)
        self._model_main = settings.llm_model_main
        self._model_fast = settings.llm_model_fast

    def generate(
        self,
        *,
        system_prompt: str,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None,
        fast: bool = False,
        media_bytes: bytes | None = None,
        media_mime: str | None = None,
    ) -> LLMResponse:
        model_name = self._model_fast if fast else self._model_main
        contents: list[Any] = []
        for msg in messages:
            role = "model" if msg.get("role") == "assistant" else "user"
            parts: list[Any] = [types.Part.from_text(text=str(msg.get("content", "")))]
            contents.append(types.Content(role=role, parts=parts))

        if media_bytes and media_mime and contents:
            contents[-1].parts.append(
                types.Part.from_bytes(data=media_bytes, mime_type=media_mime)
            )

        tool_decls: list[types.Tool] | None = None
        if tools:
            decls = [
                types.FunctionDeclaration(
                    name=t["name"],
                    description=t["description"],
                    parameters=t["parameters"],
                )
                for t in tools
            ]
            tool_decls = [types.Tool(function_declarations=decls)]

        config = types.GenerateContentConfig(
            system_instruction=system_prompt,
            tools=tool_decls,
            temperature=0.2,
        )
        resp = self._client.models.generate_content(
            model=model_name,
            contents=contents,
            config=config,
        )

        text_parts: list[str] = []
        calls: list[ToolCallRequest] = []
        if resp.candidates:
            cand = resp.candidates[0]
            if cand.content and cand.content.parts:
                for part in cand.content.parts:
                    if part.text:
                        text_parts.append(part.text)
                    if part.function_call:
                        fc = part.function_call
                        calls.append(
                            ToolCallRequest(
                                id=uuid.uuid4().hex[:8],
                                name=str(fc.name),
                                arguments=dict(fc.args or {}),
                            )
                        )

        usage = resp.usage_metadata
        return LLMResponse(
            text="\n".join(text_parts).strip(),
            tool_calls=calls,
            input_tokens=int(getattr(usage, "prompt_token_count", 0) or 0),
            output_tokens=int(getattr(usage, "candidates_token_count", 0) or 0),
        )
