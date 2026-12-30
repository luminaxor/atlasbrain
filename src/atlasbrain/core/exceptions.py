"""Custom exception hierarchy for Atlasbrain."""


class AtlasbrainError(Exception):
    """Base exception for all Atlasbrain domain errors."""


class DataFetchError(AtlasbrainError):
    """Raised when fetching data from an external provider fails."""


class DataValidationError(AtlasbrainError):
    """Raised when market or fundamental data fails quality gate validation."""


class InsufficientDataError(AtlasbrainError):
    """Raised when available observations are too few for a computation."""
