from dataclasses import dataclass

from .expression import LicenseExpression
from .intended_use import IntendedUse
from .permission import Permission
from .use_assessment import UseAssessment
from .use_restriction import UseRestrictionError


@dataclass(frozen=True, kw_only=True)
class UsePolicy:
    """
    How works are going to be used, stated once and checked against the licensing of each work before it is used.

    Attributes
    ----------
    intended_use : IntendedUse
        Use of the works.
    accepted_permissions : frozenset[Permission]
        Permissions under which a use goes ahead. By default only plainly allowed uses do; adding ``CONDITIONAL`` or
        ``UNSPECIFIED`` accepts uses that must be confirmed against the license text or with the rights holder,
        including works whose licenses may not be met together.

    Raises
    ------
    ValueError
        If ``accepted_permissions`` lacks ``ALLOWED`` or contains ``PROHIBITED``.
    """

    intended_use: IntendedUse
    accepted_permissions: frozenset[Permission] = frozenset({Permission.ALLOWED})

    def __post_init__(self) -> None:
        if Permission.ALLOWED not in self.accepted_permissions:
            raise ValueError("accepted_permissions must contain Permission.ALLOWED.")
        if Permission.PROHIBITED in self.accepted_permissions:
            raise ValueError("accepted_permissions must not contain Permission.PROHIBITED.")

    def check(self, expression: LicenseExpression, work_name: str) -> UseAssessment:
        """
        Assess the intended use of a work, raising unless it is permitted with an accepted permission.

        Parameters
        ----------
        expression : LicenseExpression
            Licensing of the work.
        work_name : str
            Name of the work, for the error.

        Returns
        -------
        UseAssessment
            Assessment, whose requirements, such as attribution, the user must fulfill.

        Raises
        ------
        UseRestrictionError
            If the licensing does not permit the use with an accepted permission.
        """
        assessment: UseAssessment = UseAssessment.of(expression, self.intended_use)
        if assessment.permission not in self.accepted_permissions:
            raise UseRestrictionError(work_name, assessment)
        return assessment
