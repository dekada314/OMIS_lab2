from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal

from .enums import OrderStatus
from .ticket import Ticket
from .transaction import Transaction


@dataclass
class Cart:
    id: int = 0
    totalAmount: Decimal = Decimal("0")
    createdAt: datetime = field(default_factory=datetime.now)
    status: OrderStatus = OrderStatus.RESERVED
    tickets: list[Ticket] = field(default_factory=list)
    transaction: Transaction | None = None

    def calculateTotal(self) -> Decimal:
        self.totalAmount = sum(
            (
                t.ticketCategory.price
                for t in self.tickets
                if t.ticketCategory is not None
            ),
            Decimal("0"),
        )
        return self.totalAmount

    def expire(self) -> None:
        if self.status != OrderStatus.RESERVED:
            return
        self.status = OrderStatus.EXPIRED
        for ticket in self.tickets:
            ticket.cancel()
            if ticket.ticketCategory is not None:
                ticket.ticketCategory.releaseQuota(1)
