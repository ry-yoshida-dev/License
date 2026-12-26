from dataclasses import replace

import pytest

from license_kit import (
    IntendedUse,
    License,
    LicenseCombination,
    Permission,
    UseKind,
    UsePolicy,
    UseRestrictionError,
)


class TestUsePolicy:
    def test_permitted_use_returns_the_assessment(self, private_use: IntendedUse) -> None:
        assessment = UsePolicy(intended_use=private_use).check(License.MIT.definition, "tiny-model")
        assert assessment.permission is Permission.ALLOWED

    def test_restricted_use_is_refused_with_its_reasons(self, private_use: IntendedUse) -> None:
        commercial: IntendedUse = replace(private_use, is_commercial=True)
        with pytest.raises(UseRestrictionError, match=r"tiny-model.*CC BY-NC 4\.0") as raised:
            _ = UsePolicy(intended_use=commercial).check(License.CC_BY_NC_4_0.definition, "tiny-model")
        assert raised.value.work_name == "tiny-model"
        assert {restriction.kind for restriction in raised.value.assessment.restrictions} == {UseKind.COMMERCIAL_USE}

    def test_conflicts_are_refused_unless_unspecified_is_accepted(self, private_use: IntendedUse) -> None:
        combined: IntendedUse = replace(private_use, is_combined=True, is_redistributed=True)
        licensing = LicenseCombination(parts=(License.GPL_3_0_ONLY.definition, License.CC_BY_NC_4_0.definition))
        with pytest.raises(UseRestrictionError, match="may conflict"):
            _ = UsePolicy(intended_use=combined).check(licensing, "bundle")
        accepted = frozenset({Permission.ALLOWED, Permission.UNSPECIFIED})
        assessment = UsePolicy(intended_use=combined, accepted_permissions=accepted).check(licensing, "bundle")
        assert assessment.conflicts

    @pytest.mark.parametrize(
        "permissions",
        [frozenset({Permission.CONDITIONAL}), frozenset({Permission.ALLOWED, Permission.PROHIBITED})],
    )
    def test_invalid_permissions_are_rejected(
        self, private_use: IntendedUse, permissions: frozenset[Permission]
    ) -> None:
        with pytest.raises(ValueError, match="accepted_permissions"):
            _ = UsePolicy(intended_use=private_use, accepted_permissions=permissions)
