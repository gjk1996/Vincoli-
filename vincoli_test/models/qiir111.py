from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Any, List, Optional

MIN_TOTALE = Decimal("15000000.00")


def _D(x: float) -> Decimal:
    return Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _money(d: Decimal) -> Decimal:
    return d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def validate_qiir111(costs: Dict[str, float]) -> Dict[str, Any]:
    """
    Ritorna:
    - totale (float)
    - checks: lista vincoli (dettaglio, limite, scostamento, suggerimento)
    - suggestions: dict {campo: valore_suggerito} (solo per campi correggibili)
    """

    A2 = _D(costs.get("A2", 0.0))
    B1 = _D(costs.get("B1", 0.0))
    C1 = _D(costs.get("C1", 0.0))
    D1 = _D(costs.get("D1", 0.0))
    D2 = _D(costs.get("D2", 0.0))
    E1 = _D(costs.get("E1", 0.0))
    F1 = _D(costs.get("F1", 0.0))

    totale = _money(A2 + B1 + C1 + D1 + D2 + E1 + F1)

    base_bcd = _money(B1 + C1 + D1)
    base_abcd = _money(A2 + B1 + C1 + D1)

    checks: List[Dict[str, Any]] = []

    def add_check(
        rule_id: str,
        title: str,
        passed: bool,
        field: Optional[str] = None,
        current: Optional[Decimal] = None,
        limit: Optional[Decimal] = None,
        suggestion: Optional[Decimal] = None,
        note: str = ""
    ):
        delta = None
        if (current is not None) and (limit is not None):
            delta = _money(current - limit)

        checks.append({
            "id": rule_id,
            "title": title,
            "passed": passed,
            "field": field,
            "current": _money(current) if current is not None else None,
            "limit": _money(limit) if limit is not None else None,
            "delta": delta,
            "suggestion": _money(suggestion) if suggestion is not None else None,
            "note": note
        })

    # Vincolo 1 – totale minimo
    add_check(
        rule_id="MIN_TOTALE",
        title="Totale progetto ≥ 15.000.000 €",
        passed=(totale >= MIN_TOTALE),
        field=None,
        current=totale,
        limit=MIN_TOTALE,
        suggestion=None,
        note="Se non rispettato, occorre aumentare uno o più importi."
    )

    # Vincolo 2 – A2 ≤ 20% (B1 + C1 + D1)
    max_a2 = _money(Decimal("0.20") * base_bcd)
    a2_ok = (A2 <= max_a2)
    add_check(
        rule_id="A2_20_BCD",
        title="A2 ≤ 20% di (B1 + C1 + D1)",
        passed=a2_ok,
        field="A2",
        current=A2,
        limit=max_a2,
        suggestion=(max_a2 if not a2_ok else None),
        note="Ridurre A2 o aumentare B1/C1/D1."
    )

    # Vincolo 3 – D2 ≤ 10% D1
    max_d2 = _money(Decimal("0.10") * D1)
    d2_ok = (D2 <= max_d2)
    add_check(
        rule_id="D2_10_D1",
        title="D2 ≤ 10% di D1",
        passed=d2_ok,
        field="D2",
        current=D2,
        limit=max_d2,
        suggestion=(max_d2 if not d2_ok else None),
        note="Ridurre D2 o aumentare D1."
    )

    # Vincolo 4 – E1 ≤ 7% (B1 + C1 + D1)
    max_e1 = _money(Decimal("0.07") * base_bcd)
    e1_ok = (E1 <= max_e1)
    add_check(
        rule_id="E1_7_BCD",
        title="E1 ≤ 7% di (B1 + C1 + D1)",
        passed=e1_ok,
        field="E1",
        current=E1,
        limit=max_e1,
        suggestion=(max_e1 if not e1_ok else None),
        note="Ridurre E1 o aumentare B1/C1/D1."
    )

    # Vincolo 5 – F1 ≤ 5% (A2 + B1 + C1 + D1)
    max_f1 = _money(Decimal("0.05") * base_abcd)
    f1_ok = (F1 <= max_f1)
    add_check(
        rule_id="F1_5_ABCD",
        title="F1 ≤ 5% di (A2 + B1 + C1 + D1)",
        passed=f1_ok,
        field="F1",
        current=F1,
        limit=max_f1,
        suggestion=(max_f1 if not f1_ok else None),
        note="Ridurre F1 o aumentare A2/B1/C1/D1."
    )

    # Suggerimenti applicabili: imposta i campi al massimo consentito
    suggestions: Dict[str, float] = {}
    for c in checks:
        if (not c["passed"]) and c["field"] and (c["suggestion"] is not None):
            suggestions[c["field"]] = float(c["suggestion"])

    return {
        "totale": float(totale),
        "checks": checks,
        "suggestions": suggestions
    }
