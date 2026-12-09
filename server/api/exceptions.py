"""Domain-specific exceptions for the recipes business logic."""

from fastapi.exceptions import RequestValidationError


class UnknownUnitError(Exception):
    """Raised when a unit is neither the ``item`` sentinel nor a known taxonomy unit."""


class UnknownIngredientError(Exception):
    """Raised when an ingredient taxonomy id is not found in the ingredients taxonomy."""


class UnitConversionNotSupportedError(Exception):
    """Raised when the requested unit change cannot be computed yet.

    Covers unit changes that would require calling the Open Food Facts parse
    API (e.g. volume <-> mass, switching to a countable unit, or
    cross-multiplying from a zero old value).
    """


class CsvParseError(Exception):
    """Raised when pasted spreadsheet data cannot be turned into ingredients.

    Carries a translation message id and its ICU params, so the HTTP layer can
    return a translated 422 ``detail`` without the CSV logic depending on a
    language.
    """

    def __init__(self, message_id: str, params: dict | None = None):
        super().__init__(message_id)
        self.message_id = message_id
        self.params = params or {}


class AsyncRequestValidationError(RequestValidationError):
    """Custom exception to distinguish async validation errors from sync ones.

    This is used to return a 422 response with a different error message
    when the request body fails async validation (e.g. language code not supported).
    """


class FrImpactClientError(Exception):
    """Base class for the french environmental impact errors caused by the request.

    The HTTP layer maps these to a 422 response. Keeping them under a common
    base lets the endpoint handle every client error the same way.
    """


class FrImpactUnsupportedCountryError(FrImpactClientError):
    """Raised when the recipe country is not supported by the FR impact score.

    Only France is supported for now. Carries the offending ``country`` so the
    HTTP layer can explain the rejection.
    """

    def __init__(self, country: str | None):
        self.country = country
        super().__init__(f"country {country!r} is not supported, only 'FR' is")


class FrImpactSkippedError(FrImpactClientError):
    """Raised when OFF skipped the ecobalyse computation.

    Carries OFF's ``reason`` (e.g. ``"insufficient_ingredients_coverage"``).
    """

    def __init__(self, reason: str | None):
        self.reason = reason
        super().__init__(f"could not compute: {reason}")


class FrImpactParseError(FrImpactClientError):
    """Raised when OFF does not parse as many ingredients as the request had.

    Carries the ``expected`` and ``actual`` counts so the HTTP layer can explain
    the parsing issue.
    """

    def __init__(self, expected: int, actual: int):
        self.expected = expected
        self.actual = actual
        super().__init__(
            f"could not parse ingredients: expected {expected} ingredients, got {actual}"
        )


class FrImpactOFFError(Exception):
    """Raised when the Open Food Facts environmental impact call failed.

    The HTTP layer maps this to a 502 response. Carries the joined OFF error
    messages (or a network fallback message) when available.
    """

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)
