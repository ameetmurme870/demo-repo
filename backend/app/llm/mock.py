"""Deterministic LLM stub for automated unit & scenario tests only."""

import re
from typing import Any

from app.llm.base import BaseLLM, LLMResponse, ToolCallRequest


class MockLLM(BaseLLM):
    """Rule-based deterministic LLM for offline pytest suites."""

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
        last = messages[-1]["content"] if messages else ""
        lower = str(last).lower()

        # If tool observation was just returned, summarize it concisely
        if "[tool_result]" in lower:
            match = re.search(r"\[tool_result\]\s*(.*)", str(last), re.DOTALL | re.IGNORECASE)
            summary = match.group(1).strip() if match else "Done."
            return LLMResponse(text=f"Completed: {summary}")

        if "bill" in lower and "rice" in lower:
            return LLMResponse(
                tool_calls=[
                    ToolCallRequest(
                        id="tc-1",
                        name="create_invoice_from_names",
                        arguments={
                            "customer_name": "Ramesh" if "ramesh" in lower else None,
                            "items": [
                                {"product_name": "Basmati Rice", "qty": 5},
                                {"product_name": "Sunflower Oil", "qty": 2},
                            ],
                            "payment_method": "cash",
                        },
                    )
                ]
            )

        if "available" in lower or "stock" in lower:
            return LLMResponse(
                tool_calls=[
                    ToolCallRequest(
                        id="tc-2",
                        name="check_stock",
                        arguments={"query": "Basmati Rice" if "rice" in lower else "all"},
                    )
                ]
            )

        if "sales" in lower:
            return LLMResponse(
                tool_calls=[
                    ToolCallRequest(
                        id="tc-3",
                        name="get_sales_summary",
                        arguments={"period": "today"},
                    )
                ]
            )

        if "remind" in lower and ("unpaid" in lower or "overdue" in lower):
            return LLMResponse(
                tool_calls=[
                    ToolCallRequest(
                        id="tc-4",
                        name="broadcast_payment_reminders",
                        arguments={"tone": "polite"},
                    )
                ]
            )

        if media_bytes and media_mime and media_mime.startswith("image/"):
            return LLMResponse(
                tool_calls=[
                    ToolCallRequest(
                        id="tc-5",
                        name="check_stock",
                        arguments={"query": "Basmati Rice"},
                    )
                ]
            )

        return LLMResponse(text="I can help with billing, stock checks, dues, and sales reports.")
