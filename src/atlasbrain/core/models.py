"""Core domain models and ticker normalization contracts for Atlasbrain."""

import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

_JP_CODE_PATTERN = re.compile(r"[1-9][0-9A-Z][0-9][0-9A-Z]", re.ASCII)


def _ensure_utc(value: datetime, field_name: str) -> datetime:
    """Validate that a datetime is timezone-aware and convert it to UTC."""
    if value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field_name} must be timezone-aware.")
    return value.astimezone(UTC)


def normalize_ticker(raw_ticker: str) -> str:
    """Normalize a raw ticker string and append `.T` for Japanese security codes."""
    ticker = raw_ticker.strip().upper()

    if not ticker:
        raise ValueError("Ticker symbol must not be empty.")
    if not ticker.isascii():
        raise ValueError(
            f"Ticker symbol must contain only ASCII characters: {raw_ticker!r}"
        )

    if "." in ticker:
        return ticker

    if _JP_CODE_PATTERN.fullmatch(ticker):
        return f"{ticker}.T"

    return ticker


@dataclass
class EngineOutput:
    """Represent a standardized analysis result emitted by an analyzer engine."""

    ticker: str
    engine_name: str
    score: float
    metrics: dict[str, float] = field(default_factory=dict)
    alerts: list[str] = field(default_factory=list)
    details: dict[str, Any] = field(default_factory=dict)
    as_of: datetime = field(kw_only=True)
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        """Normalize fields and validate score bounds and UTC timestamps."""
        self.ticker = normalize_ticker(self.ticker)
        self.engine_name = self.engine_name.strip()
        if not self.engine_name:
            raise ValueError("Engine name must not be empty.")
        if not 0.0 <= self.score <= 100.0:
            raise ValueError(f"Score must be between 0.0 and 100.0: {self.score}")
        self.as_of = _ensure_utc(self.as_of, "as_of")
        self.updated_at = _ensure_utc(self.updated_at, "updated_at")
