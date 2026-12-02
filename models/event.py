from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal

from .enums import EventFormat, EventStatus
from .ticket_category import TicketCategory


@dataclass
class Event:
    id: int = 0
    title: str = ""
    format: EventFormat = EventFormat.OFFLINE
    location: str = ""
    startTime: datetime = field(default_factory=datetime.now)
    endTime: datetime = field(default_factory=datetime.now)
    description: str = ""
    status: EventStatus = EventStatus.DRAFT
    basePopularityScore: float = 0.0
    ticketCategories: list[TicketCategory] = field(default_factory=list)
    _observers: list[object] = field(default_factory=list, repr=False)

    def updateStatus(self, status: EventStatus) -> None:
        allowed = {
            EventStatus.DRAFT: {
                EventStatus.PENDING_MODERATION,
                EventStatus.CANCELLED,
            },
            EventStatus.PENDING_MODERATION: {
                EventStatus.DRAFT,
                EventStatus.PUBLISHED,
                EventStatus.CANCELLED,
            },
            EventStatus.PUBLISHED: {
                EventStatus.DRAFT,
                EventStatus.PENDING_MODERATION,
                EventStatus.COMPLETED,
                EventStatus.CANCELLED,
            },
            EventStatus.CANCELLED: set(),
            EventStatus.COMPLETED: set(),
        }
        if status != self.status and status not in allowed[self.status]:
            raise ValueError("Недопустимый переход статуса мероприятия")
        self.status = status

    def updateDetails(self) -> None:
        if not self.title.strip() or not self.location.strip():
            raise ValueError("Укажите название и локацию")
        if self.endTime <= self.startTime:
            raise ValueError("Дата окончания должна быть позже начала")
        if not self.ticketCategories:
            raise ValueError("Добавьте категорию билетов")

    def updateSchedule(
        self, newStart: datetime, newEnd: datetime, reason: str
    ) -> None:
        if newEnd <= newStart:
            raise ValueError("Некорректные даты")
        self.startTime = newStart
        self.endTime = newEnd
        self.notifyObservers(reason)

    def registerObserver(self, observer: object) -> None:
        self._observers.append(observer)

    def removeObserver(self, observer: object) -> None:
        if observer in self._observers:
            self._observers.remove(observer)

    def notifyObservers(self, notification: object) -> None:
        for observer in self._observers:
            if callable(observer):
                observer(notification)

    def getTags(self) -> list[object]:
        return []
