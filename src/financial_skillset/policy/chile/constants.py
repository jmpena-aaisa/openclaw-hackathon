from __future__ import annotations

APV_REGIME_A_BONUS_RATE = 0.15
APV_REGIME_A_ANNUAL_BONUS_CAP_CLP = 411_888.0
APV_REGIME_B_ANNUAL_UF_LIMIT = 600.0
APV_CROSSOVER_MONTHLY_INCOME_CLP = 4_780_000.0

CHILE_MONTHLY_TAX_BRACKETS: list[tuple[float, float]] = [
    (938_817.0, 0.00),
    (2_086_260.0, 0.04),
    (3_477_100.0, 0.08),
    (4_867_940.0, 0.135),
    (6_258_780.0, 0.23),
    (8_345_040.0, 0.304),
    (float("inf"), 0.40),
]

AFP_BASELINE_RETURNS: dict[str, float] = {
    "A": 0.1059,
    "B": 0.0896,
    "C": 0.0631,
    "D": 0.0384,
    "E": 0.0229,
}
