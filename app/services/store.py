from __future__ import annotations

from dataclasses import dataclass, field

from app.tax_engine.models import RegimeComparison, SalaryBreakdown


@dataclass
class StoredCalculation:
    id: int
    salary: SalaryBreakdown
    result: RegimeComparison


class CalculationStore:
    """In-process store — used when PostgreSQL is unavailable."""

    def __init__(self) -> None:
        self._records: dict[int, StoredCalculation] = {}
        self._next_id = 1

    def save(self, salary: SalaryBreakdown, result: RegimeComparison) -> int:
        calc_id = self._next_id
        self._next_id += 1
        self._records[calc_id] = StoredCalculation(id=calc_id, salary=salary, result=result)
        return calc_id

    def get(self, calc_id: int) -> StoredCalculation | None:
        return self._records.get(calc_id)


calculation_store = CalculationStore()
