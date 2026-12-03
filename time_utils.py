from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from config import Config


def application_timezone():
    name = Config.TIMEZONE
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError:
        if name == "America/Asuncion":
            # Paraguay uses UTC-03:00 year-round; this fallback supports Windows
            # hosts that do not have the IANA timezone database installed.
            return timezone(timedelta(hours=-3), name="America/Asuncion")
        return datetime.now().astimezone().tzinfo or timezone.utc


def real_local_now():
    return datetime.now(application_timezone())


def local_now():
    now = real_local_now()
    if Config.DEVELOPMENT_MODE and Config.DATE_SIMULATION_ENABLED:
        return now + timedelta(days=Config.DATE_SIMULATION_DAYS)
    return now


def local_today():
    return local_now().date()
