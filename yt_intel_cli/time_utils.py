import re
from datetime import datetime, timedelta, timezone

_UNIT_MAP = {
    "s": "seconds",
    "m": "minutes",
    "h": "hours",
    "d": "days",
    "w": "weeks",
}

_PATTERN = re.compile(r"^(\d+)([smhdw])$")


def parse_duration(raw: str) -> timedelta:
    match = _PATTERN.match(raw.strip())
    if not match:
        raise ValueError(
            f"Invalid duration {raw!r}. Expected format: <number><unit> "
            f"(e.g. 14d, 2h, 30m, 1w, 7s)"
        )
    value, unit = int(match.group(1)), match.group(2)
    return timedelta(**{_UNIT_MAP[unit]: value})


def since_utc(raw: str) -> datetime:
    delta = parse_duration(raw)
    return datetime.now(tz=timezone.utc) - delta
