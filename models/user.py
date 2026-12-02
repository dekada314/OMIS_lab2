from dataclasses import dataclass, field
from itertools import count
from uuid import uuid4
from .cart import Cart
from .enums import GlobalRole, EventStatus
from .event import Event
from .ticket import Ticket
from .registration_form import RegistrationForm

_ids = count(2000)


@dataclass
class User:
    id: int = 0
    email: str = ""
    passwordHash: str = ""
    fullName: str = ""
    role: GlobalRole = GlobalRole.USER
    organizerRating: float = 0.0
    organizerReviewsCount: int = 0
    carts: list[Cart] = field(default_factory=list)
    events: list[Event] = field(default_factory=list)
    _catalog: list[Event] = field(default_factory=list, repr=False)

    def createEvent(self) -> Event:
        event = Event(id=next(_ids))
        self.events.append(event)
        if self._catalog is not self.events:
            self._catalog.append(event)
        return event

    def bookTicket(self, catId: int, count: int) -> Cart:
        category = next(
            (
                c
                for e in (self._catalog or self.events)
                if e.status == EventStatus.PUBLISHED
                for c in e.ticketCategories
                if c.id == catId
            ),
            None,
        )
        if category is None or not category.reserveQuota(count):
            raise ValueError("Категория недоступна или недостаточно мест")
        cart = Cart(id=next(_ids))
        for _ in range(count):
            ticket = Ticket(
                id=next(_ids),
                code=uuid4().hex.upper(),
                passTier=category.name,
                ticketCategory=category,
                registrationForm=RegistrationForm(id=next(_ids)),
            )
            category.tickets.append(ticket)
            cart.tickets.append(ticket)
        cart.calculateTotal()
        self.carts.append(cart)
        return cart

    def recalculateOrganizerRating(self) -> None:
        # Declared in base UML; reviews extension intentionally excluded.
        pass
