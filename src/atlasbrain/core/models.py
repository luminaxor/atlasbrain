import re
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

_JP_CODE_PATTERN = re.compile(r"[1-9][0-9A-Z][0-9][0-9A-Z]", re.ASCII)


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
    updated_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    def __post_init__(self) -> None:
        """Normalize the ticker and validate score bounds and timezone awareness."""
        self.ticker = normalize_ticker(self.ticker)
        self.engine_name = self.engine_name.strip()
        if not self.engine_name:
            raise ValueError("Engine name must not be empty.")
        if not 0.0 <= self.score <= 100.0:
            raise ValueError(f"Score must be between 0.0 and 100.0: {self.score}")
        if self.updated_at.tzinfo is None:
            raise ValueError("updated_at must be timezone-aware.")
