import pytest

from atlasbrain.core.exceptions import (
    AtlasbrainError,
    DataFetchError,
    DataValidationError,
    InsufficientDataError,
)


@pytest.mark.parametrize(
    "exc_cls",
    [
        DataFetchError,
        DataValidationError,
        InsufficientDataError,
    ],
)
def test_domain_exceptions_inherit_from_atlasbrain_error(
    exc_cls: type[AtlasbrainError],
) -> None:
    """Verify all domain exceptions inherit from AtlasbrainError and preserve messages."""
    assert issubclass(AtlasbrainError, Exception)
    assert issubclass(exc_cls, AtlasbrainError)

    with pytest.raises(AtlasbrainError, match="sample failure"):
        raise exc_cls("sample failure")


def test_value_error_is_separate_from_domain_exceptions() -> None:
    """Verify standard ValueError is not conflated with AtlasbrainError."""
    assert not issubclass(ValueError, AtlasbrainError)
