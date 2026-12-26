from dataclasses import replace

from license_kit import DatasetTerms, IntendedUse, License, LicenseCombination, Permission, UseAssessment, UseKind


class TestDatasetTerms:
    def test_values_are_the_identifiers(self) -> None:
        for dataset in DatasetTerms:
            assert dataset.definition.identifier == dataset.value
            assert DatasetTerms(dataset.value) is dataset

    def test_commercial_use_of_trained_weights_is_unspecified(self, private_use: IntendedUse) -> None:
        commercial: IntendedUse = replace(private_use, is_commercial=True)
        weights = LicenseCombination(parts=(License.APACHE_2_0.definition, DatasetTerms.COCO.definition))
        assessment: UseAssessment = UseAssessment.of(weights, commercial)
        assert assessment.permission is Permission.UNSPECIFIED
        assert {restriction.kind for restriction in assessment.restrictions} == {UseKind.COMMERCIAL_USE}

    def test_objects365_leaves_non_research_use_open(self, private_use: IntendedUse) -> None:
        assessment: UseAssessment = UseAssessment.of(DatasetTerms.OBJECTS365.definition, private_use)
        assert assessment.permission is Permission.UNSPECIFIED
        research: IntendedUse = replace(private_use, is_research_only=True)
        assert UseAssessment.of(DatasetTerms.OBJECTS365.definition, research).permission is Permission.ALLOWED
