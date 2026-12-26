from dataclasses import dataclass

from .intended_use import IntendedUse
from .permission import Permission
from .use_policy import UsePolicy


@dataclass(frozen=True, kw_only=True)
class UsePolicyConfig:
    """
    ``UsePolicy`` in the shape of a configuration file section, built by any dataclass builder.

    The accepted permissions are stated as one boolean each, since ``ALLOWED`` is always accepted and ``PROHIBITED``
    never is, so the section maps one-to-one onto the fields, with ``intended_use`` as a nested section of its seven
    items.

    Attributes
    ----------
    intended_use : IntendedUse
        Use of the works, every item stated.
    is_conditional_accepted : bool
        Whether uses permitted only under further conditions of the license text go ahead.
    is_unspecified_accepted : bool
        Whether uses the terms leave unsettled, including works whose licenses may not be met together, go ahead.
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

    def to_policy(self) -> UsePolicy:
        """
        Build the policy of this configuration.

        Returns
        -------
        UsePolicy
            Policy checking ``intended_use`` under ``accepted_permissions``.
        """
        return UsePolicy(intended_use=self.intended_use, accepted_permissions=self.accepted_permissions)
