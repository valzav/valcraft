from datetime import date


def parse_date(text: str | None) -> date | None:
    """Read a date in ISO 8601 form, such as 2027-03-01, or None when there is none."""
    return date.fromisoformat(text) if text else None


def format_date(value: date | None) -> str | None:
    """Write a date in ISO 8601 form, or None when there is none."""
    return value.isoformat() if value else None
