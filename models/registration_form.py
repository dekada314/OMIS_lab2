from dataclasses import dataclass, field
from datetime import datetime, timedelta
from decimal import Decimal


@dataclass
class RegistrationForm:
    id: int = 0
    attendeeName: str = ""
    attendeeEmail: str = ""
    formData: dict = field(default_factory=dict)
