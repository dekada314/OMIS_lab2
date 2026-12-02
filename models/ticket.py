from __future__ import annotations
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .ticket_category import TicketCategory

from .registration_form import RegistrationForm


@dataclass
class Ticket:
    id: int = 0
    code: str = ""
    reservedUntil: datetime = field(
        default_factory=lambda: datetime.now() + timedelta(minutes=15)
    )
    passTier: str = ""
    isRevoked: bool = False
    # Composition: exactly one RegistrationForm.
    registrationForm: RegistrationForm = field(default_factory=RegistrationForm)
    # Association: one TicketCategory per Ticket.
    ticketCategory: TicketCategory | None = field(default=None, repr=False)

    def cancel(self) -> None:
        self.isRevoked = True
