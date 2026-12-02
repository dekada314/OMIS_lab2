"""Local educational application. No real payments or external services."""

import json
import hashlib
import hmac
import secrets
import threading
import webbrowser
from datetime import datetime, timedelta
from decimal import Decimal
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
from dataclasses import asdict
from models import *
from models.user import _ids


def password(value):
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac(
        "sha256", value.encode(), salt.encode(), 120000
    ).hex()
    return salt + ":" + digest


def verify_password(value, stored):
    salt, expected = stored.split(":", 1)
    digest = hashlib.pbkdf2_hmac(
        "sha256", value.encode(), salt.encode(), 120000
    ).hex()
    return hmac.compare_digest(digest, expected)


def require(condition, message):
    if not condition:
        raise ValueError(message)


class Application:

    def __init__(self):
        self.events, self.transactions, self.sessions = [], [], {}
        self.moderation_notes = {}
        self.lock = threading.RLock()
        self.users = [
            User(
                id=1,
                email="attendee@event.ru",
                passwordHash=password("password"),
                fullName="Иванов Иван",
                _catalog=self.events,
            ),
            User(
                id=2,
                email="organizer@event.ru",
                passwordHash=password("password"),
                fullName="Организатор",
                _catalog=self.events,
            ),
            Administrator(
                id=3,
                adminId=1,
                email="admin@event.ru",
                passwordHash=password("password"),
                fullName="Администратор",
                _catalog=self.events,
                _transactions=self.transactions,
                _moderatedEvents=self.events,
            ),
        ]
        for owner, title, fmt, loc, desc, status, price, quota, day in [
            (
                self.users[1],
                "Конференция HighLoad & Architecture 2026",
                EventFormat.OFFLINE,
                "Москва, Технопарк",
                "Доклады по микросервисам, распределенным базам данных и системному анализу.",
                EventStatus.PUBLISHED,
                3500,
                42,
                15,
            ),
            (
                self.users[0],
                "Product & Design Summit",
                EventFormat.HYBRID,
                "Санкт-Петербург, Экспофорум + Online",
                "Практические кейсы проектирования UI/UX, продуктовой аналитики и роста.",
                EventStatus.PUBLISHED,
                2500,
                80,
                22,
            ),
            (
                self.users[0],
                "Зимний митап по системному анализу",
                EventFormat.OFFLINE,
                "Москва, ул. Тверская, 12",
                "Разбор практических кейсов BPMN, ER и UML моделирования.",
                EventStatus.DRAFT,
                1500,
                50,
                25,
            ),
            (
                self.users[1],
                "Форум по архитектуре ПО",
                EventFormat.ONLINE,
                "Online",
                "Обсуждение архитектуры приложений.",
                EventStatus.PENDING_MODERATION,
                1000,
                30,
                28,
            ),
        ]:
            e = owner.createEvent()
            e.title = title
            e.format = fmt
            e.location = loc
            e.description = desc
            e.status = status
            e.startTime = datetime(2026, 11, day, 10)
            e.endTime = e.startTime + timedelta(hours=9)
            e.ticketCategories.append(
                TicketCategory(
                    id=next(_ids),
                    name="Standard Pass",
                    price=Decimal(price),
                    totalQuota=quota,
                    availableQuota=quota,
                )
            )

    def expire(self):
        for u in self.users:
            for c in u.carts:
                if c.status == OrderStatus.RESERVED and any(
                    t.reservedUntil <= datetime.now() for t in c.tickets
                ):
                    c.expire()

    def event(self, ident):
        return next((e for e in self.events if e.id == int(ident)), None)

    def cart(self, u, ident):
        c = next((c for c in u.carts if c.id == int(ident)), None)
        require(c is not None, "Заказ не найден")
        return c

    def describe_event(self, e):
        return dict(
            id=e.id,
            title=e.title,
            format=e.format.value,
            location=e.location,
            description=e.description,
            status=e.status.value,
            note=self.moderation_notes.get(e.id, ""),
            start=e.startTime.isoformat(),
            end=e.endTime.isoformat(),
            categories=[
                dict(
                    id=c.id,
                    name=c.name,
                    price=str(c.price),
                    total=c.totalQuota,
                    available=c.availableQuota,
                )
                for c in e.ticketCategories
            ],
            sold=sum(
                len(
                    [
                        t
                        for t in c.tickets
                        if not t.isRevoked
                        and any(
                            x.status == OrderStatus.PAID
                            and any(y is t for y in x.tickets)
                            for u in self.users
                            for x in u.carts
                        )
                    ]
                )
                for c in e.ticketCategories
            ),
        )

    def describe_cart(self, c):
        return dict(
            id=c.id,
            total=str(c.totalAmount),
            status=c.status.value,
            seconds=max(
                0,
                int(
                    (
                        min(t.reservedUntil for t in c.tickets) - datetime.now()
                    ).total_seconds()
                ),
            ),
            tickets=[
                dict(
                    id=t.id,
                    code=t.code
                    if c.status == OrderStatus.PAID and not t.isRevoked
                    else "",
                    category=t.passTier,
                    revoked=t.isRevoked,
                    event=next(
                        (
                            e.title
                            for e in self.events
                            if any(
                                x is t.ticketCategory
                                for x in e.ticketCategories
                            )
                        ),
                        "",
                    ),
                )
                for t in c.tickets
            ],
        )

    def dispatch(self, action, data, token):
        with self.lock:
            self.expire()
            if action == "login":
                u = next(
                    (
                        u
                        for u in self.users
                        if u.email == data.get("email", "").strip().lower()
                        and verify_password(
                            data.get("password", ""), u.passwordHash
                        )
                    ),
                    None,
                )
                require(
                    u is not None and u.role.value == data.get("role"),
                    "Неверные учетные данные или роль",
                )
                token = secrets.token_urlsafe(32)
                self.sessions[token] = u
                return dict(token=token, role=u.role.value)
            if action == "signup":
                email = data.get("email", "").strip().lower()
                name = data.get("name", "").strip()
                pw = data.get("password", "")
                require(
                    "@" in email and name and len(pw) >= 6,
                    "Укажите имя, email и пароль от 6 символов",
                )
                require(
                    not any(u.email == email for u in self.users),
                    "Email уже зарегистрирован",
                )
                u = User(
                    id=next(_ids),
                    email=email,
                    passwordHash=password(pw),
                    fullName=name,
                    _catalog=self.events,
                )
                self.users.append(u)
                token = secrets.token_urlsafe(32)
                self.sessions[token] = u
                return dict(token=token, role=u.role.value)
            u = self.sessions.get(token)
            require(u is not None, "Войдите в систему")
            if action == "logout":
                self.sessions.pop(token, None)
                return {}
            if action == "state":
                return dict(
                    user=dict(
                        name=u.fullName, role=u.role.value, email=u.email
                    ),
                    events=[
                        self.describe_event(e)
                        for e in self.events
                        if e.status == EventStatus.PUBLISHED
                    ],
                    own=[self.describe_event(e) for e in u.events],
                    carts=[self.describe_cart(c) for c in u.carts],
                    pending=[
                        self.describe_event(e)
                        for e in self.events
                        if e.status == EventStatus.PENDING_MODERATION
                    ]
                    if isinstance(u, Administrator)
                    else [],
                    allEvents=[self.describe_event(e) for e in self.events]
                    if isinstance(u, Administrator)
                    else [],
                    transactions=[
                        dict(
                            id=t.id,
                            amount=str(t.amount),
                            status=t.status.value,
                            date=str(t.processedAt or ""),
                        )
                        for t in self.transactions
                    ]
                    if isinstance(u, Administrator)
                    else [],
                )
            if action == "book":
                require(
                    u.role == GlobalRole.USER, "Недоступно для администратора"
                )
                count = data["count"]
                require(
                    type(count) is int and count > 0,
                    "Количество билетов должно быть целым положительным числом",
                )
                return self.describe_cart(
                    u.bookTicket(int(data["category"]), count)
                )
            if action in ("register", "pay", "expire", "fail"):
                c = self.cart(u, data["cart"])
                require(
                    c.status == OrderStatus.RESERVED,
                    "Бронь уже завершена или истекла",
                )
                if action == "register":
                    name = data["name"].strip()
                    email = data["email"].strip()
                    require(name and "@" in email, "Заполните ФИО и email")
                    for t in c.tickets:
                        t.registrationForm.attendeeName = name
                        t.registrationForm.attendeeEmail = email
                        t.registrationForm.formData = {
                            "organization": data.get("organization", "")
                        }
                elif action == "pay":
                    require(
                        all(t.registrationForm.attendeeName for t in c.tickets),
                        "Сначала заполните анкету",
                    )
                    t = Transaction(id=next(_ids), amount=c.totalAmount)
                    require(t.processPayment(), "Ошибка оплаты")
                    c.transaction = t
                    self.transactions.append(t)
                    c.status = OrderStatus.PAID
                else:
                    if action == "fail":
                        t = Transaction(
                            id=next(_ids),
                            amount=c.totalAmount,
                            status=TransactionStatus.FAILED,
                            processedAt=datetime.now(),
                        )
                        c.transaction = t
                        self.transactions.append(t)
                    c.expire()
                return self.describe_cart(c)
            if action == "save":
                e = self.event(data["id"]) if data.get("id") else None
                require(
                    u.role == GlobalRole.USER or e is not None, "Недоступно"
                )
                require(
                    not data.get("id")
                    or (
                        e is not None
                        and (
                            isinstance(u, Administrator)
                            or any(x is e for x in u.events)
                        )
                    ),
                    "Нет доступа к мероприятию",
                )
                require(
                    e is None
                    or e.status
                    not in (EventStatus.CANCELLED, EventStatus.COMPLETED),
                    "Событие закрыто",
                )
                title = data["title"].strip()
                loc = data["location"].strip()
                fmt = EventFormat(data["format"])
                desc = data["description"].strip()
                start = datetime.fromisoformat(data["start"])
                end = datetime.fromisoformat(data["end"])
                price = Decimal(data["price"])
                quota = int(data["quota"])
                name = data["category"].strip()
                require(
                    title
                    and loc
                    and name
                    and start < end
                    and price.is_finite()
                    and price >= 0
                    and quota > 0,
                    "Проверьте данные мероприятия",
                )
                if e and e.ticketCategories:
                    cat = e.ticketCategories[0]
                    used = cat.totalQuota - cat.availableQuota
                    require(quota >= used, "Квота меньше числа занятых мест")
                else:
                    used = 0
                    cat = TicketCategory(id=next(_ids))
                if e is None:
                    e = u.createEvent()
                    e.ticketCategories.append(cat)
                e.title = title
                e.location = loc
                e.format = fmt
                e.description = desc
                e.updateSchedule(start, end, "Редактирование")
                cat.name = name
                cat.price = price
                cat.totalQuota = quota
                cat.availableQuota = quota - used
                e.updateDetails()
                e.updateStatus(
                    EventStatus.PENDING_MODERATION
                    if data["submit"]
                    else EventStatus.DRAFT
                )
                if data["submit"]:
                    self.moderation_notes.pop(e.id, None)
                return self.describe_event(e)
            if action == "cancel":
                e = self.event(data["id"])
                require(
                    e
                    and (
                        isinstance(u, Administrator)
                        or any(x is e for x in u.events)
                    ),
                    "Нет доступа",
                )
                require(
                    e.status
                    not in (EventStatus.CANCELLED, EventStatus.COMPLETED),
                    "Событие закрыто",
                )
                require(data.get("reason", "").strip(), "Укажите причину")
                e.updateStatus(EventStatus.CANCELLED)
                for person in self.users:
                    for c in person.carts:
                        if not any(
                            any(
                                t.ticketCategory is cat
                                for cat in e.ticketCategories
                            )
                            for t in c.tickets
                        ):
                            continue
                        if c.status == OrderStatus.RESERVED:
                            c.expire()
                        elif c.status == OrderStatus.PAID:
                            if c.transaction:
                                c.transaction.processRefund()
                            for t in c.tickets:
                                t.cancel()
                            c.status = OrderStatus.CANCELLED
                return {}
            require(
                isinstance(u, Administrator), "Требуются права администратора"
            )
            if action == "moderate":
                e = self.event(data["id"])
                require(
                    e and e.status == EventStatus.PENDING_MODERATION,
                    "Событие не на модерации",
                )
                require(type(data["decision"]) is bool, "Некорректное решение")
                if not data["decision"]:
                    require(data.get("reason", "").strip(), "Укажите замечания")
                self.moderation_notes[e.id] = data.get("reason", "")
                u.moderateEvent(e.id, data["decision"])
                return {}
            if action == "report":
                r = u.generateReport("Все время")
                return dict(
                    id=r.id,
                    period=r.period,
                    total=str(r.totalRevenue),
                    violations=r.violationsSummary,
                    created=str(r.createdAt),
                )
            if action == "revoke":
                t = next(
                    (
                        t
                        for person in self.users
                        for c in person.carts
                        if c.status == OrderStatus.PAID
                        for t in c.tickets
                        if t.id == int(data["id"])
                    ),
                    None,
                )
                require(t and not t.isRevoked, "Билет не найден")
                require(data.get("reason", "").strip(), "Укажите причину")
                u._revokedTickets.append(t)
                u.revokeTicket(t.id, data["reason"])
                return {}
            raise ValueError("Неизвестная операция")


class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, app, directory, **kwargs):
        self.app = app
        super().__init__(*args, directory=directory, **kwargs)

    def do_POST(self):
        try:
            require(self.path.startswith("/api/"), "Неизвестный адрес")
            n = int(self.headers.get("Content-Length", "0"))
            require(0 <= n <= 65536, "Слишком большой запрос")
            data = json.loads(self.rfile.read(n) or b"{}")
            result = self.app.dispatch(
                self.path[5:], data, self.headers.get("Authorization", "")
            )
            status = 200
        except (ValueError, KeyError, TypeError, ArithmeticError) as e:
            result = {"error": str(e)}
            status = 400
        raw = json.dumps(result, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)


if __name__ == "__main__":
    app = Application()
    directory = Path(__file__).resolve().parent / "static"
    with ThreadingHTTPServer(
        ("127.0.0.1", 8000), partial(Handler, app=app, directory=str(directory))
    ) as server:
        print("EventPlatform: http://127.0.0.1:8000 (Ctrl+C to stop)")
        webbrowser.open("http://127.0.0.1:8000")
        server.serve_forever()
