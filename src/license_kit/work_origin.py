import urllib.parse
from dataclasses import dataclass


@dataclass(frozen=True, kw_only=True)
class WorkOrigin:
    """
    Who made a work and where it is published, for the attribution its license requires.

    A work is code, model weights, a dataset, or anything else distributed under a license.

    Attributes
    ----------
    authors : str
        Authors or organization to credit, such as ``"Nicolas Carion et al., Facebook AI Research"``.
    project_url : str
        Page of the project that publishes the work.
    paper_url : str | None
        Paper describing the work, or ``None`` when there is none.

    Raises
    ------
    ValueError
        If ``authors`` is blank or a URL is not an absolute HTTP(S) URL.
    """

    authors: str
    project_url: str
    paper_url: str | None = None

    def __post_init__(self) -> None:
        if not self.authors.strip():
            raise ValueError("authors must not be blank.")
        for url in (self.project_url, self.paper_url):
            if url is None:
                continue
            parts: urllib.parse.SplitResult = urllib.parse.urlsplit(url)
            if parts.scheme not in {"http", "https"} or not parts.netloc:
                raise ValueError(f"URLs must be absolute HTTP(S) URLs. got {url!r}")
