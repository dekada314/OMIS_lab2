from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal

from .ticket import Ticket


@dataclass
class TicketCategory:
    id: int = 0
    name: str = ""
    price: Decimal = Decimal("0")
    totalQuota: int = 0
    availableQuota: int = 0
    tickets: list[Ticket] = field(default_factory=list, repr=False)

    def reserveQuota(self, count: int) -> bool:
        if type(count) is not int or count <= 0 or count > self.availableQuota:
            return False
        self.availableQuota -= count
        return True

    def releaseQuota(self, count: int) -> None:
        if (
            type(count) is not int
            or count <= 0
            or self.availableQuota + count > self.totalQuota
        ):
            raise ValueError("Некорректный возврат квоты")
        self.availableQuota += count
