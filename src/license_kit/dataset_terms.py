from enum import Enum
from functools import cache

from .definition import LicenseDefinition
from .obligation_condition import ObligationCondition
from .obligation_trigger import ObligationTrigger
from .permission import Permission
from .terms import LicenseTerms
from .work_scope import WorkScope


class DatasetTerms(Enum):
    """
    Terms of well-known datasets, as they bear on model weights trained on them.

    Whether the terms of training data reach the weights trained on it is legally unsettled, so the terms are modelled
    without guessing: what a dataset's own terms state for the data is kept for the weights only where following it
    cannot harm the user, such as attributing the annotations, and every point the terms leave open for the weights is
    ``Permission.UNSPECIFIED``, to be confirmed with the rights holders. Combine the terms of every training dataset
    with the license of the weights in a `LicenseCombination`. Values are the ``LicenseRef-`` identifiers of the
    definitions.

    Attributes
    ----------
    COCO
        Microsoft COCO (https://cocodataset.org/#termsofuse): the annotations are licensed under CC BY 4.0 by the COCO
        Consortium; the consortium does not own the images, whose use "must abide by the Flickr Terms of Use", and
        many carry non-commercial Creative Commons licenses. Commercial use of weights trained on them is unspecified;
        attribution follows the annotations' CC BY 4.0 when the weights are redistributed.
    OBJECTS365
        Objects365 (https://www.objects365.org/download.html): "available for the academic purpose only"; the
        annotations are licensed under CC BY 4.0 by the Objects365 Consortium, and the images follow the Flickr Terms
        of Use and must not be distributed. Commercial and other non-research use of weights trained on it is
        unspecified; attribution follows the annotations' CC BY 4.0 when the weights are redistributed.
    """

    COCO = "LicenseRef-COCO-Terms-of-Use"
    OBJECTS365 = "LicenseRef-Objects365-License"

    @property
    def definition(self) -> LicenseDefinition:
        """
        The terms of the dataset as a license of the weights trained on it.

        Returns
        -------
        LicenseDefinition
            Definition whose identifier is the value of this member, built once and shared.
        """
        return _definition(self)


_ATTRIBUTION_ON_REDISTRIBUTION: ObligationCondition = ObligationCondition(
    trigger=ObligationTrigger.REDISTRIBUTION, scope=WorkScope.ANY_FORM
)


def _trained_weights_terms(non_research_use: Permission) -> LicenseTerms:
    return LicenseTerms(
        commercial_use=Permission.UNSPECIFIED,
        non_research_use=non_research_use,
        ai_training=Permission.ALLOWED,
        modification=Permission.ALLOWED,
        redistribution=Permission.ALLOWED,
        modified_redistribution=Permission.ALLOWED,
        network_service=Permission.ALLOWED,
        attribution=_ATTRIBUTION_ON_REDISTRIBUTION,
        modification_notice=None,
        source_disclosure=None,
        downstream_terms=None,
        share_alike=None,
    )


@cache
def _definition(dataset: DatasetTerms) -> LicenseDefinition:
    match dataset:
        case DatasetTerms.COCO:
            return LicenseDefinition(
                title="COCO Terms of Use, as they bear on weights trained on COCO",
                short_title="COCO terms",
                identifier=dataset.value,
                url="https://cocodataset.org/#termsofuse",
                terms=_trained_weights_terms(non_research_use=Permission.ALLOWED),
            )
        case DatasetTerms.OBJECTS365:
            return LicenseDefinition(
                title="Objects365 license, as it bears on weights trained on Objects365",
                short_title="Objects365 terms",
                identifier=dataset.value,
                url="https://www.objects365.org/download.html",
                terms=_trained_weights_terms(non_research_use=Permission.UNSPECIFIED),
            )
