from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal

from .enums import EventStatus, GlobalRole, TransactionStatus
from .event import Event
from .summary_report import SummaryReport
from .ticket import Ticket
from .user import User


@dataclass
class Administrator(User):
    role: GlobalRole = GlobalRole.ADMIN
    adminId: int = 0
    _moderatedEvents: list[Event] = field(default_factory=list)
    _revokedTickets: list[Ticket] = field(default_factory=list)
    _reports: list[SummaryReport] = field(default_factory=list)

    _transactions: list = field(default_factory=list, repr=False)
    _violations: list[str] = field(default_factory=list, repr=False)

    def moderateEvent(self, eventId: int, decision: bool) -> None:
        for event in self._moderatedEvents:
            if (
                event.id == eventId
                and event.status == EventStatus.PENDING_MODERATION
            ):
                event.updateStatus(
                    EventStatus.PUBLISHED if decision else EventStatus.DRAFT
                )

    def revokeTicket(self, ticketId: int, reason: str) -> None:
        for ticket in self._revokedTickets:
            if ticket.id == ticketId:
                ticket.cancel()
                self._violations.append(reason)

    def generateReport(self, period: str) -> SummaryReport:
        report = SummaryReport(
            id=len(self._reports) + 1,
            period=period,
            totalRevenue=sum(
                (
                    t.amount
                    for t in self._transactions
                    if t.status == TransactionStatus.SUCCESS
                ),
                Decimal("0"),
            ),
            violationsSummary="; ".join(self._violations),
        )
        self._reports.append(report)
        return report
