class ScraperError(Exception):
    """Base exception for all scraper errors."""

    pass


class RequestError(ScraperError):
    """Exception raised when an HTTP request fails."""

    pass


class ParsingError(ScraperError):
    """Exception raised when parsing of the raw data fails."""

    pass


class DataExtractionError(ScraperError):
    """Exception raised when the expected data is not found in the response."""

    pass
