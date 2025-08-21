from __future__ import annotations
from datetime import datetime, timedelta, timezone

MIN_DELTA = timedelta(minutes=20)
MAX_DELTA = timedelta(days=10)


def validate_tiktok_schedule(publish_at_utc: datetime) -> None:
    if publish_at_utc.tzinfo is None:
        raise ValueError("publish_at deve estar em UTC (com timezone).")
    now = datetime.now(timezone.utc)
    if publish_at_utc - now < MIN_DELTA:
        raise ValueError(
            "publish_at deve ser pelo menos 20 minutos no futuro (UTC).")
    if publish_at_utc - now > MAX_DELTA:
        raise ValueError(
            "publish_at deve ser no máximo 10 dias no futuro (UTC).")


def coerce_headless(browser: str, headless: bool) -> tuple[bool, list[str]]:
    warnings = []
    if headless and browser != "chrome":
        warnings.append(
            "Headless é suportado apenas em Chrome; desabilitando headless.")
        return False, warnings
    return headless, warnings
