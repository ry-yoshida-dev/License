from .use_assessment import UseAssessment


class UseRestrictionError(Exception):
    """
    The licensing of a work does not permit an intended use under a ``UsePolicy``.

    Attributes
    ----------
    work_name : str
        Name of the work refused, such as a model or a dataset.
    assessment : UseAssessment
        Assessment listing which license restricts which kind of use, and any conflicting licenses.
    """

    def __init__(self, work_name: str, assessment: UseAssessment) -> None:
        """
        Describe the restrictions and conflicts.

        Parameters
        ----------
        work_name : str
            Name of the work refused.
        assessment : UseAssessment
            Assessment of the intended use, with at least one restriction or conflict.
        """
        reasons: list[str] = sorted(
            f"{restriction.license.short_title} {restriction.permission.value} for {restriction.kind}"
            for restriction in assessment.restrictions
        )
        reasons.extend(
            f"{conflicting.short_title} may conflict with the other licenses"
            for conflicting in sorted(assessment.conflicts, key=lambda definition: definition.title)
        )
        super().__init__(f"the licensing of {work_name} does not permit the intended use: " + "; ".join(reasons))
        self.work_name: str = work_name
        self.assessment: UseAssessment = assessment
