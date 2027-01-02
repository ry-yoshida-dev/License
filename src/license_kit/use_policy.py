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

    ``ALLOWED`` is always accepted and ``PROHIBITED`` never is, so the permissions accepted beyond plainly allowed uses
    are one boolean each, and a configuration file section, such as a Hydra config built with DictConfigHandler or
    any dataclass builder, maps one-to-one onto the fields, with ``intended_use`` as a nested section of its seven
    items.

    Attributes
    ----------
    intended_use : IntendedUse
        Use of the works, every item stated.
    is_conditional_accepted : bool
        Whether uses permitted only under further conditions of the license text, such as prior approval, go ahead;
        they must be confirmed against the license text.
    is_unspecified_accepted : bool
        Whether uses the terms leave unsettled, including works whose licenses may not be met together and works
        whose licensing is undeclared, go ahead; they must be confirmed with the rights holders.
    """

    intended_use: IntendedUse
    is_conditional_accepted: bool = False
    is_unspecified_accepted: bool = False

    @property
    def accepted_permissions(self) -> frozenset[Permission]:
        """
        Permissions under which a use goes ahead.

        Returns
        -------
        frozenset[Permission]
            ``ALLOWED``, with ``CONDITIONAL`` and ``UNSPECIFIED`` when accepted.
        """
        permissions: set[Permission] = {Permission.ALLOWED}
        if self.is_conditional_accepted:
            permissions.add(Permission.CONDITIONAL)
        if self.is_unspecified_accepted:
            permissions.add(Permission.UNSPECIFIED)
        return frozenset(permissions)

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
        assessment: UseAssessment = UseAssessment.assess(expression, self.intended_use)
        if assessment.permission not in self.accepted_permissions:
            raise UseRestrictionError(work_name, assessment)
        return assessment
