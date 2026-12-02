from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal

from .enums import TransactionStatus


@dataclass
class Transaction:
    id: int = 0
    amount: Decimal = Decimal("0")
    status: TransactionStatus = TransactionStatus.PENDING
    processedAt: datetime | None = None

    def processPayment(self) -> bool:
        if (
            self.status != TransactionStatus.PENDING
            or not self.amount.is_finite()
            or self.amount < 0
        ):
            return False
        self.status = TransactionStatus.SUCCESS
        self.processedAt = datetime.now()
        return True

    def processRefund(self) -> bool:
        if self.status != TransactionStatus.SUCCESS:
            return False
        self.status = TransactionStatus.REFUNDED
        self.processedAt = datetime.now()
        return True
