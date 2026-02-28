from __future__ import annotations


def as_scenario_statement(text: str) -> str:
    """Enforce non-imperative language for compliance-safe advisory phrasing."""
    lowered = text.lower()
    if lowered.startswith("debes") or lowered.startswith("compra") or lowered.startswith("vende"):
        return f"En escenarios similares, {text[0].lower() + text[1:]}"
    if lowered.startswith("invierte"):
        return f"En escenarios similares, suele considerarse que {text[0].lower() + text[1:]}"
    return text
