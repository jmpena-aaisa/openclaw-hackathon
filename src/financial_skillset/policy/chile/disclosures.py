from __future__ import annotations

from financial_skillset.models import DisclosureBlock

MANDATORY_SPANISH_DISCLOSURES = [
    "Esta herramienta proporciona informacion educativa y simulaciones con fines ilustrativos.",
    "No constituye asesoria de inversion personalizada conforme a la Ley 21.521.",
    "Las rentabilidades pasadas no garantizan resultados futuros.",
    "Las respuestas son generadas por inteligencia artificial y pueden contener errores.",
    "Consulte un asesor profesional antes de tomar decisiones de inversion.",
]


def default_disclosure_block() -> DisclosureBlock:
    return DisclosureBlock(
        legal_context="Ley 21.521 (Chile) - uso educacional/no asesoria personalizada.",
        disclaimers=MANDATORY_SPANISH_DISCLOSURES,
    )
