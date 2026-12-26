import pytest
from dataclass_initializer import DataclassInitializer
from omegaconf import OmegaConf

from license_kit import IntendedUse, License, Permission, UsePolicy, UsePolicyConfig, UseRestrictionError

INTENDED_USE_SECTION: dict[str, object] = {
    "is_commercial": True,
    "is_research_only": False,
    "is_used_for_ai_training": False,
    "is_modified": False,
    "is_combined": True,
    "is_redistributed": True,
    "is_offered_over_network": False,
}


class TestUsePolicyConfig:
    def test_intended_use_builds_from_its_section(self) -> None:
        use: IntendedUse = DataclassInitializer.build(IntendedUse, OmegaConf.create(INTENDED_USE_SECTION))
        assert use == IntendedUse(
            is_commercial=True,
            is_research_only=False,
            is_used_for_ai_training=False,
            is_modified=False,
            is_combined=True,
            is_redistributed=True,
            is_offered_over_network=False,
        )

    def test_section_with_only_the_use_accepts_allowed_uses(self) -> None:
        config: UsePolicyConfig = DataclassInitializer.build(
            UsePolicyConfig, OmegaConf.create({"intended_use": INTENDED_USE_SECTION})
        )
        assert config.accepted_permissions == frozenset({Permission.ALLOWED})
        assert config.to_policy() == UsePolicy(intended_use=config.intended_use)

    @pytest.mark.parametrize(
        ("is_conditional_accepted", "is_unspecified_accepted", "accepted"),
        [
            (True, False, {Permission.ALLOWED, Permission.CONDITIONAL}),
            (False, True, {Permission.ALLOWED, Permission.UNSPECIFIED}),
            (True, True, {Permission.ALLOWED, Permission.CONDITIONAL, Permission.UNSPECIFIED}),
        ],
    )
    def test_each_flag_accepts_its_permission(
        self, *, is_conditional_accepted: bool, is_unspecified_accepted: bool, accepted: set[Permission]
    ) -> None:
        section: dict[str, object] = {
            "intended_use": INTENDED_USE_SECTION,
            "is_conditional_accepted": is_conditional_accepted,
            "is_unspecified_accepted": is_unspecified_accepted,
        }
        policy: UsePolicy = DataclassInitializer.build(UsePolicyConfig, OmegaConf.create(section)).to_policy()
        assert policy.accepted_permissions == frozenset(accepted)

    def test_built_policy_checks_like_one_written_in_code(self) -> None:
        refusing: UsePolicy = DataclassInitializer.build(
            UsePolicyConfig, OmegaConf.create({"intended_use": INTENDED_USE_SECTION})
        ).to_policy()
        with pytest.raises(UseRestrictionError, match="some-model"):
            _ = refusing.check(License.CC_BY_NC_4_0.definition, "some-model")
        assert refusing.check(License.MIT.definition, "some-library").permission is Permission.ALLOWED

    def test_unstated_use_items_are_refused(self) -> None:
        section: dict[str, object] = {key: value for key, value in INTENDED_USE_SECTION.items() if key != "is_modified"}
        with pytest.raises(ValueError, match="is_modified"):
            _ = DataclassInitializer.build(UsePolicyConfig, OmegaConf.create({"intended_use": section}))

    def test_permission_sets_cannot_be_written_in_the_section(self) -> None:
        section: dict[str, object] = {"intended_use": INTENDED_USE_SECTION, "accepted_permissions": ["allowed"]}
        with pytest.raises(ValueError, match="Unexpected keys"):
            _ = DataclassInitializer.build(UsePolicyConfig, OmegaConf.create(section))
