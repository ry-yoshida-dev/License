import pytest

from license_kit import WorkOrigin


class TestWorkOrigin:
    def test_valid_origin(self) -> None:
        origin = WorkOrigin(
            authors="Example Lab", project_url="https://example.com", paper_url="https://arxiv.org/abs/1"
        )
        assert origin.paper_url == "https://arxiv.org/abs/1"

    @pytest.mark.parametrize(
        ("authors", "project_url", "paper_url"),
        [(" ", "https://example.com", None), ("Lab", "example.com", None), ("Lab", "https://a.org", "ftp://a.org/p")],
    )
    def test_invalid_origin(self, authors: str, project_url: str, paper_url: str | None) -> None:
        with pytest.raises(ValueError, match=r"authors|project_url|paper_url"):
            _ = WorkOrigin(authors=authors, project_url=project_url, paper_url=paper_url)
