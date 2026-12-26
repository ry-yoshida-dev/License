from .definition import LicenseDefinition
from .permission import Permission
from .terms import LicenseTerms

UNDECLARED_LICENSE: LicenseDefinition = LicenseDefinition(
    title="Licensing not declared",
    short_title="Undeclared",
    identifier="LicenseRef-Undeclared",
    url=None,
    terms=LicenseTerms(
        commercial_use=Permission.UNSPECIFIED,
        non_research_use=Permission.UNSPECIFIED,
        ai_training=Permission.UNSPECIFIED,
        modification=Permission.UNSPECIFIED,
        redistribution=Permission.UNSPECIFIED,
        modified_redistribution=Permission.UNSPECIFIED,
        network_service=Permission.UNSPECIFIED,
        attribution=None,
        modification_notice=None,
        source_disclosure=None,
        downstream_terms=None,
        share_alike=None,
    ),
)
"""
Licensing of a work nobody declared, such as local weights given without their license: every kind of use is
unspecified, so a ``UsePolicy`` refuses the work unless it accepts unspecified uses, and no obligation is assumed.
"""
