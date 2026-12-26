from dataclasses import replace

import pytest
from dataclass_initializer import DataclassInitializer
from omegaconf import OmegaConf

from license_kit import (
    UNDECLARED_LICENSE,
    IntendedUse,
    License,
    LicenseCombination,
    Permission,
    UseKind,
    UsePolicy,
    UseRestrictionError,
)

INTENDED_USE_SECTION: dict[str, object] = {
    "is_commercial": True,
    "is_research_only": False,
    "is_used_for_ai_training": False,
    "is_modified": False,
    "is_combined": True,
    "is_redistributed": True,
    "is_offered_over_network": False,
}


class TestUsePolicy:
    def test_permitted_use_returns_the_assessment(self, private_use: IntendedUse) -> None:
        assessment = UsePolicy(intended_use=private_use).check(License.MIT, "tiny-model")
        assert assessment.permission is Permission.ALLOWED

    def test_restricted_use_is_refused_with_its_reasons(self, private_use: IntendedUse) -> None:
        commercial: IntendedUse = replace(private_use, is_commercial=True)
        with pytest.raises(UseRestrictionError, match=r"tiny-model.*CC BY-NC 4\.0") as raised:
            _ = UsePolicy(intended_use=commercial).check(License.CC_BY_NC_4_0, "tiny-model")
        assert raised.value.work_name == "tiny-model"
        assert {restriction.kind for restriction in raised.value.assessment.restrictions} == {UseKind.COMMERCIAL_USE}

    def test_conflicts_are_refused_unless_unspecified_is_accepted(self, private_use: IntendedUse) -> None:
        combined: IntendedUse = replace(private_use, is_combined=True, is_redistributed=True)
        licensing = LicenseCombination(parts=(License.GPL_3_0_ONLY, License.CC_BY_NC_4_0))
        with pytest.raises(UseRestrictionError, match="may conflict"):
            _ = UsePolicy(intended_use=combined).check(licensing, "bundle")
        assessment = UsePolicy(intended_use=combined, is_unspecified_accepted=True).check(licensing, "bundle")
        assert assessment.conflicts

    def test_undeclared_licensing_is_refused_unless_unspecified_is_accepted(self, private_use: IntendedUse) -> None:
        with pytest.raises(UseRestrictionError, match="Undeclared unspecified"):
            _ = UsePolicy(intended_use=private_use).check(UNDECLARED_LICENSE, "local-weights")
        assessment = UsePolicy(intended_use=private_use, is_unspecified_accepted=True).check(
            UNDECLARED_LICENSE, "local-weights"
        )
        assert assessment.permission is Permission.UNSPECIFIED
        assert not assessment.requirements

    @pytest.mark.parametrize(
        ("is_conditional_accepted", "is_unspecified_accepted", "accepted"),
        [
            (False, False, {Permission.ALLOWED}),
            (True, False, {Permission.ALLOWED, Permission.CONDITIONAL}),
            (False, True, {Permission.ALLOWED, Permission.UNSPECIFIED}),
            (True, True, {Permission.ALLOWED, Permission.CONDITIONAL, Permission.UNSPECIFIED}),
        ],
    )
    def test_each_flag_accepts_its_permission(
        self,
        private_use: IntendedUse,
        *,
        is_conditional_accepted: bool,
        is_unspecified_accepted: bool,
        accepted: set[Permission],
    ) -> None:
        policy: UsePolicy = UsePolicy(
            intended_use=private_use,
            is_conditional_accepted=is_conditional_accepted,
            is_unspecified_accepted=is_unspecified_accepted,
        )
        assert policy.accepted_permissions == frozenset(accepted)


class TestUsePolicySection:
    def test_section_maps_one_to_one_onto_the_fields(self, private_use: IntendedUse) -> None:
        section: dict[str, object] = {
            "intended_use": INTENDED_USE_SECTION,
            "is_unspecified_accepted": True,
        }
        policy: UsePolicy = DataclassInitializer.build(UsePolicy, OmegaConf.create(section))
        assert policy == UsePolicy(
            intended_use=replace(private_use, is_commercial=True, is_combined=True, is_redistributed=True),
            is_unspecified_accepted=True,
        )

    def test_section_with_only_the_use_accepts_allowed_uses(self) -> None:
        policy: UsePolicy = DataclassInitializer.build(
            UsePolicy, OmegaConf.create({"intended_use": INTENDED_USE_SECTION})
        )
        assert policy.accepted_permissions == frozenset({Permission.ALLOWED})
        with pytest.raises(UseRestrictionError, match="some-model"):
            _ = policy.check(License.CC_BY_NC_4_0, "some-model")
        assert policy.check(License.MIT, "some-library").permission is Permission.ALLOWED

    def test_unstated_use_items_are_refused(self) -> None:
        section: dict[str, object] = {key: value for key, value in INTENDED_USE_SECTION.items() if key != "is_modified"}
        with pytest.raises(ValueError, match="is_modified"):
            _ = DataclassInitializer.build(UsePolicy, OmegaConf.create({"intended_use": section}))

    def test_permission_sets_cannot_be_written_in_the_section(self) -> None:
        section: dict[str, object] = {"intended_use": INTENDED_USE_SECTION, "accepted_permissions": ["allowed"]}
        with pytest.raises(ValueError, match="Unexpected keys"):
            _ = DataclassInitializer.build(UsePolicy, OmegaConf.create(section))
