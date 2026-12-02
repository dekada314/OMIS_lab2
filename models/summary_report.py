from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal


@dataclass
class SummaryReport:
    id: int = 0
    period: str = ""
    totalRevenue: Decimal = Decimal("0")
    violationsSummary: str = ""
    createdAt: datetime = field(default_factory=datetime.now)
