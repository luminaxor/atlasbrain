import re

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
