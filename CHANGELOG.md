# Changelog

All notable changes are recorded here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and versions follow
[Semantic Versioning](https://semver.org/); before 1.0.0, a minor version may break
the API.

## [Unreleased]

### Changed

- **Breaking:** `UseAssessment.of` is `UseAssessment.assess`.

## [0.5.0] - 2026-12-28

### Added

- `DatasetTerms.ADE20K` and `DatasetTerms.CITYSCAPES`, the terms of the semantic and panoptic segmentation datasets.
  Cityscapes forbids the commercial use of models trained on it.

### Changed

- **Breaking:** classes named after an action or a value are named after what they do. The old names are gone:

| Before | After |
| ------ | ----- |
| `license_kit.http_url.HttpUrl` | `license_kit.http_url_validator.HttpUrlValidator` |

## [0.4.0] - 2026-12-27

### Added

- `DatasetTerms.MSMT17`, the terms of the person re-identification dataset.

## [0.3.0] - 2026-12-26

### Added

- `License` and `DatasetTerms` members are `LicenseExpression`s themselves (an `alternatives` property), so
  `LicenseCombination(parts=(License.APACHE_2_0, DatasetTerms.COCO))` and `UseAssessment.of(License.MIT, use)`
  need no `.definition`.
- `UNDECLARED_LICENSE`, the licensing of a work nobody declared: every use unspecified, no obligation.
- `DatasetTerms.IMAGENET_21K`, under the same Terms of Access as ImageNet-1K.

### Changed

- **Breaking:** `UsePolicy` is a configuration file section as it is: `intended_use`, `is_conditional_accepted` and
  `is_unspecified_accepted`. `accepted_permissions` is a property derived from the two booleans and can no longer
  be passed; `UsePolicy(intended_use=use, accepted_permissions=frozenset({ALLOWED, UNSPECIFIED}))` becomes
  `UsePolicy(intended_use=use, is_unspecified_accepted=True)`.
- **Breaking:** redistributing weights trained on ImageNet-1K, as is or modified, is `Permission.UNSPECIFIED`
  instead of allowed, as the Terms of Access restrict who may be given the data.
- The URL errors of `LicenseDefinition` and `WorkOrigin` name the field, such as `project_url must be an absolute
  HTTP(S) URL`.

### Removed

- **Breaking:** `UsePolicyConfig`; build `UsePolicy` from the same section instead, without `to_policy()`.
