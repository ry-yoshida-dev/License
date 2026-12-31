from dataclasses import replace

import pytest

from license_kit import (
    DatasetTerms,
    IntendedUse,
    License,
    LicenseCombination,
    Obligation,
    Permission,
    UseAssessment,
    UseKind,
)


class TestDatasetTerms:
    def test_values_are_the_identifiers(self) -> None:
        for dataset in DatasetTerms:
            assert dataset.definition.identifier == dataset.value
            assert DatasetTerms(dataset.value) is dataset

    def test_commercial_use_of_trained_weights_is_unspecified(self, private_use: IntendedUse) -> None:
        commercial: IntendedUse = replace(private_use, is_commercial=True)
        weights = LicenseCombination(parts=(License.APACHE_2_0, DatasetTerms.COCO))
        assessment: UseAssessment = UseAssessment.assess(weights, commercial)
        assert assessment.permission is Permission.UNSPECIFIED
        assert {restriction.kind for restriction in assessment.restrictions} == {UseKind.COMMERCIAL_USE}

    def test_objects365_leaves_non_research_use_open(self, private_use: IntendedUse) -> None:
        assessment: UseAssessment = UseAssessment.assess(DatasetTerms.OBJECTS365, private_use)
        assert assessment.permission is Permission.UNSPECIFIED
        research: IntendedUse = replace(private_use, is_research_only=True)
        assert UseAssessment.assess(DatasetTerms.OBJECTS365, research).permission is Permission.ALLOWED

    @pytest.mark.parametrize("dataset", [DatasetTerms.IBUG_300W, DatasetTerms.AMASS, DatasetTerms.CITYSCAPES])
    def test_terms_addressing_trained_models_prohibit_commercial_use(
        self, dataset: DatasetTerms, private_use: IntendedUse
    ) -> None:
        commercial: IntendedUse = replace(private_use, is_commercial=True, is_research_only=True)
        assessment: UseAssessment = UseAssessment.assess(dataset.definition, commercial)
        assert assessment.permission is Permission.PROHIBITED
        assert {restriction.kind for restriction in assessment.restrictions} == {UseKind.COMMERCIAL_USE}

    @pytest.mark.parametrize(
        ("dataset", "is_attributed"),
        [
            (DatasetTerms.MPII_HUMAN_POSE, True),
            (DatasetTerms.POSETRACK18, True),
            (DatasetTerms.COCO_WHOLEBODY, True),
            (DatasetTerms.CROWDPOSE, False),
            (DatasetTerms.AMASS, False),
            (DatasetTerms.ADE20K, True),
            (DatasetTerms.CITYSCAPES, True),
        ],
    )
    def test_redistribution_brings_attribution_of_attributed_annotations(
        self, dataset: DatasetTerms, private_use: IntendedUse, *, is_attributed: bool
    ) -> None:
        redistributed: IntendedUse = replace(private_use, is_redistributed=True)
        assessment: UseAssessment = UseAssessment.assess(dataset.definition, redistributed)
        obligations: set[Obligation] = {requirement.obligation for requirement in assessment.requirements}
        assert (Obligation.ATTRIBUTION in obligations) is is_attributed

    def test_terms_on_the_data_alone_leave_commercial_use_unspecified(self, private_use: IntendedUse) -> None:
        commercial: IntendedUse = replace(private_use, is_commercial=True, is_research_only=True)
        assessment: UseAssessment = UseAssessment.assess(DatasetTerms.FREIHAND, commercial)
        assert assessment.permission is Permission.UNSPECIFIED
        assert {restriction.kind for restriction in assessment.restrictions} == {UseKind.COMMERCIAL_USE}

    @pytest.mark.parametrize("dataset", [DatasetTerms.IMAGENET_1K, DatasetTerms.IMAGENET_21K, DatasetTerms.MSMT17])
    def test_redistributing_weights_is_unspecified_where_the_data_must_not_be(
        self, dataset: DatasetTerms, private_use: IntendedUse
    ) -> None:
        research: IntendedUse = replace(private_use, is_research_only=True)
        assert UseAssessment.assess(dataset, research).permission is Permission.ALLOWED
        redistributed: IntendedUse = replace(research, is_redistributed=True)
        assessment: UseAssessment = UseAssessment.assess(dataset, redistributed)
        assert assessment.permission is Permission.UNSPECIFIED
        assert {restriction.kind for restriction in assessment.restrictions} == {UseKind.REDISTRIBUTION}

    def test_members_are_licensings_themselves(self) -> None:
        for dataset in DatasetTerms:
            assert dataset.alternatives == (frozenset({dataset.definition}),)
