from urllib.parse import SplitResult, urlsplit


class HttpUrlValidator:
    """
    Validates the absolute HTTP(S) URLs that licenses and work origins link to.
    """

    @staticmethod
    def validate(url: str, name: str) -> None:
        """
        Raise unless a URL is an absolute HTTP or HTTPS URL.

        Parameters
        ----------
        url : str
            URL to check.
        name : str
            Name of the field holding the URL, for the error.

        Raises
        ------
        ValueError
            If ``url`` has another scheme or no host.
        """
        parts: SplitResult = urlsplit(url)
        if parts.scheme not in ("http", "https") or not parts.netloc:
            raise ValueError(f"{name} must be an absolute HTTP(S) URL. got {url!r}")
