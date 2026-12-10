"""Smart fallback & deterministic LLM adapter with human-friendly localized explanations."""

import json
import re
from typing import Any

from app.llm.base import BaseLLM, LLMResponse, ToolCallRequest


def _extract_lang(system_prompt: str) -> str:
    match = re.search(r"Owner language:\s*([a-z]{2})", system_prompt.lower())
    return match.group(1) if match else "en"


def _format_tool_result(raw_summary: str, lang: str) -> str:
    try:
        data = json.loads(raw_summary)
    except Exception:
        return f"Completed: {raw_summary}"

    if isinstance(data, dict) and "total_sales" in data:
        cnt = data.get("invoice_count", 0)
        tot = data.get("total_sales", 0.0)
        col = data.get("collected", 0.0)
        if lang == "hi":
            return f"आज कुल {cnt} बिल बने हैं। कुल बिक्री ₹{tot} है और ₹{col} प्राप्त हुए हैं।"
        if lang == "kn":
            return f"ಇಂದು ಒಟ್ಟು {cnt} ಬಿಲ್‌ಗಳು ಆಗಿವೆ. ಒಟ್ಟು ಮಾರಾಟ ₹{tot} ಮತ್ತು ಸಂಗ್ರಹ ₹{col} ಆಗಿದೆ."
        if lang == "ta":
            return f"இன்று {cnt} பில்கள் உள்ளன. மொத்த விற்பனை ₹{tot}, வசூல் ₹{col}."
        return f"Today you have {cnt} invoices totaling ₹{tot}, with ₹{col} collected so far."

    if isinstance(data, list):
        if not data:
            return {
                "hi": "स्टॉक की जांच पूरी हुई — कोई आइटम कम नहीं मिला।",
                "kn": "ಸ್ಟಾಕ್ ಪರಿಶೀಲನೆ ಪೂರ್ಣಗೊಂಡಿದೆ — ಯಾವುದೇ ವಸ್ತು ಕಡಿಮೆ ಇಲ್ಲ.",
                "ta": "இருப்பு சோதனை முடிந்தது — குறைந்த பொருட்கள் இல்லை.",
            }.get(lang, "Stock check complete — no matching items found.")
        top = ", ".join(
            f"{x.get('name', 'Item')} ({x.get('stock_qty', 0)} {x.get('unit', '')})"
            for x in data[:4]
        )
        if lang == "hi":
            return f"वर्तमान स्टॉक स्थिति: {top}।"
        if lang == "kn":
            return f"ಪ್ರಸ್ತುತ ಸ್ಟಾಕ್ ವಿವರ: {top}."
        if lang == "ta":
            return f"தற்போதைய இருப்பு: {top}."
        return f"Here is your live stock snapshot: {top}."

    return f"Completed: {raw_summary}"


class MockLLM(BaseLLM):
    """Rule-based conversational LLM when no external LLM API key is configured."""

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
        lang = _extract_lang(system_prompt)
        last = messages[-1]["content"] if messages else ""
        lower = str(last).lower()

        if "[tool_result]" in lower:
            match = re.search(r"\[tool_result\]\s*(.*)", str(last), re.DOTALL | re.IGNORECASE)
            summary = match.group(1).strip() if match else "Done."
            return LLMResponse(text=_format_tool_result(summary, lang))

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

        if "available" in lower or "stock" in lower or "कम" in lower or "ಸ್ಟಾಕ್" in lower:
            return LLMResponse(
                tool_calls=[
                    ToolCallRequest(
                        id="tc-2",
                        name="check_stock",
                        arguments={"query": "Basmati Rice" if "rice" in lower else "all"},
                    )
                ]
            )

        if "sales" in lower or "बिक्री" in lower or "ಮಾರಾಟ" in lower:
            return LLMResponse(
                tool_calls=[
                    ToolCallRequest(
                        id="tc-3",
                        name="get_sales_summary",
                        arguments={"period": "today"},
                    )
                ]
            )

        if "remind" in lower and ("unpaid" in lower or "overdue" in lower or "udhaar" in lower):
            return LLMResponse(
                tool_calls=[
                    ToolCallRequest(
                        id="tc-4",
                        name="broadcast_payment_reminders",
                        arguments={"tone": "polite"},
                    )
                ]
            )

        if "1000" in lower or "limit" in lower or "rule" in lower or "autonomy" in lower:
            hi_txt = (
                "₹1,000 की सीमा दो जगह काम करती है: (1) ग्राहक उधार सीमा — "
                "अधिकतम ₹1,000 का बकाया बिल; (2) AI ऑटो-अनुमोदन सीमा — "
                "₹1,000 तक के कार्य अपने-आप चलते हैं, बड़े कार्य Approval Inbox में रुकते हैं।"
            )
            kn_txt = (
                "₹1,000 ಮಿತಿ: (1) ಗ್ರಾಹಕರ ಗರಿಷ್ಠ ಉಧಾರ್ ಮಿತಿ; "
                "(2) AI ಸ್ವಯಂ-ಅನುಮೋದನೆ ಮಿತಿ — ₹1,000 ಒಳಗಿನ ಕೆಲಸ ತಾನಾಗಿಯೇ ನಡೆಯುತ್ತದೆ."
            )
            en_txt = (
                "The ₹1,000 setting has two meanings in UDYAM: "
                "(1) On Customers & Udhaar, it is that customer's Max Unpaid Credit Limit. "
                "(2) On Automation Rules, it is the AI Auto-Approve Limit — UDYAM AI runs "
                "low-risk tasks up to ₹1,000 automatically; larger ones wait in Approval Inbox."
            )
            return LLMResponse(text={"hi": hi_txt, "kn": kn_txt}.get(lang, en_txt))

        if "whatsapp" in lower:
            return LLMResponse(
                text=(
                    "Open WhatsApp Connect in the sidebar to link your phone number, then click "
                    "'AI: Send Udhaar Reminders' to send instant reminders directly via WhatsApp."
                )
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

        return LLMResponse(
            text={
                "hi": "नमस्ते! मैं UDYAM AI हूँ। आज की बिक्री, कम स्टॉक या WhatsApp के बारे में पूछें।",
                "kn": "ನಮಸ್ಕಾರ! ನಾನು UDYAM AI. ಇಂದಿನ ಮಾರಾಟ, ಸ್ಟಾಕ್ ಅಥವಾ WhatsApp ಬಗ್ಗೆ ಕೇಳಿ.",
                "ta": "வணக்கம்! நான் UDYAM AI. இன்றைய விற்பனை அல்லது சரக்கு பற்றி கேளுங்கள்.",
            }.get(
                lang,
                "Namaste! I am UDYAM JARVIS. Ask me for today's sales, low stock alerts, "
                "creating a bill, explaining the ₹1,000 limit, or WhatsApp payment reminders.",
            )
        )
