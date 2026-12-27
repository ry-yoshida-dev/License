from dataclasses import dataclass

from .http_url_validator import HttpUrlValidator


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
        HttpUrlValidator.validate(self.project_url, "project_url")
        if self.paper_url is not None:
            HttpUrlValidator.validate(self.paper_url, "paper_url")
