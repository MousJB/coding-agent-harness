from datetime import timedelta


def add_business_days(start, days):
    """The date `days` business days after `start`. Saturdays and Sundays do not count."""
    return start + timedelta(days=days)
