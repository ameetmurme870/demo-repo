"""Specialist agent definitions with restricted tool subsets (Phase 8)."""

SPECIALIST_TOOL_MAP: dict[str, tuple[str, ...]] = {
    "billing": ("create_invoice_from_names",),
    "inventory": ("check_stock",),
    "comms": ("broadcast_payment_reminders",),
    "analytics": ("get_sales_summary",),
    "operations": ("remember",),
}


def get_specialist_tools(specialist_name: str) -> tuple[str, ...]:
    """Return the restricted tool names allowed for a specialist agent."""
    return SPECIALIST_TOOL_MAP.get(specialist_name, ())
