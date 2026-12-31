from datetime import UTC, datetime, timedelta, timezone
from typing import Any

import pytest

from atlasbrain.core.models import EngineOutput, normalize_ticker


@pytest.mark.parametrize(
    ("raw_ticker", "expected"),
    [
        ("  7203  ", "7203.T"),
        ("130a", "130A.T"),
        ("aapl", "AAPL"),
        ("7203.T", "7203.T"),
        ("brk.b", "BRK.B"),
    ],
)
def test_normalize_ticker_valid(raw_ticker: str, expected: str) -> None:
    """Verify valid raw ticker symbols are normalized as expected."""
    assert normalize_ticker(raw_ticker) == expected


@pytest.mark.parametrize(
    ("raw_ticker", "match_pattern"),
    [
        ("", "must not be empty"),
        ("   ", "must not be empty"),
        ("７２０３", "ASCII"),
        ("トヨタ", "ASCII"),
    ],
)
def test_normalize_ticker_invalid(raw_ticker: str, match_pattern: str) -> None:
    """Verify invalid raw ticker symbols raise ValueError."""
    with pytest.raises(ValueError, match=match_pattern):
        normalize_ticker(raw_ticker)


def test_engine_output_valid() -> None:
    """Verify EngineOutput normalizes fields, converts timestamps to UTC, and isolates mutables."""
    jst = timezone(timedelta(hours=9))
    as_of_jst = datetime(2026, 12, 30, 15, 0, tzinfo=jst)
    as_of_utc = datetime(2026, 12, 30, 6, 0, tzinfo=UTC)

    first = EngineOutput(
        ticker=" 7203 ",
        engine_name=" risk_var ",
        score=0.0,
        as_of=as_of_jst,
    )
    second = EngineOutput(
        ticker="aapl",
        engine_name="buffett",
        score=100.0,
        as_of=as_of_utc,
        updated_at=as_of_jst,
    )

    assert first.ticker == "7203.T"
    assert first.engine_name == "risk_var"
    assert first.score == 0.0
    assert first.as_of == as_of_utc
    assert first.as_of.tzinfo == UTC
    assert first.updated_at.tzinfo == UTC
    assert first.metrics == {}
    assert first.alerts == []
    assert first.details == {}

    assert second.score == 100.0
    assert second.updated_at == as_of_utc
    assert second.updated_at.tzinfo == UTC

    first.alerts.append("high volatility")
    assert second.alerts == []


def test_engine_output_requires_as_of() -> None:
    """Verify EngineOutput rejects instantiation without an explicit as_of timestamp."""
    with pytest.raises(TypeError, match="as_of"):
        EngineOutput(ticker="7203", engine_name="risk_var", score=50.0)  # type: ignore[call-arg]


@pytest.mark.parametrize(
    ("overrides", "match_pattern"),
    [
        ({"engine_name": ""}, "Engine name must not be empty"),
        ({"engine_name": "   "}, "Engine name must not be empty"),
        ({"ticker": "   "}, "must not be empty"),
        ({"score": -0.1}, "Score must be between"),
        ({"score": 100.1}, "Score must be between"),
        ({"score": float("nan")}, "Score must be between"),
        ({"as_of": datetime(2026, 12, 30, 6, 0)}, "as_of must be timezone-aware"),
        (
            {"updated_at": datetime(2026, 12, 30, 6, 0)},
            "updated_at must be timezone-aware",
        ),
    ],
)
def test_engine_output_invalid(overrides: dict[str, Any], match_pattern: str) -> None:
    """Verify EngineOutput raises ValueError for invalid field values."""
    params: dict[str, Any] = {
        "ticker": "7203",
        "engine_name": "risk_var",
        "score": 50.0,
        "as_of": datetime(2026, 12, 30, 6, 0, tzinfo=UTC),
    }
    params.update(overrides)
    with pytest.raises(ValueError, match=match_pattern):
        EngineOutput(**params)
