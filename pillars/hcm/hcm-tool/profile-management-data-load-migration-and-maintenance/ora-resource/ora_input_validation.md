# Talent Profile Data Loader Validation

Core's live registered-object and UCM-template checks establish section and
attribute support before these rules execute. Evaluate only captured records
from the current Data Loader session. Never reread the source or guess a
discriminator, attribute, parent key, default or transformation.

## Complete profile records

For an explicitly requested complete new-profile source, check populated root
ProfileCode keys for uniqueness and supplied child ProfileCode references
against those roots. The root rows carry ProfileCode and ProfileTypeCode.
Use `scripts/profile_captured_records.py --complete-create` on the session's
captured `records` only when the user requested complete new-profile creation.
For updates, including child-only updates or mixed existing/new profiles,
omit that flag and leave existing-target relationships to server validation.
Do not reject a blank optional ProfileCode or require that key for sources
using another server-supported identity. Core's live contract determines
required attributes and alternatives. The helper performs no network or
source-file reads and does not change the captured records.

## Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| CUSTOM_TALENT_PROFILE | Talent Profile | TP.VALIDATE_COMPLETE_SET | step | 1 | validate_input | valid->TP.EXECUTION_BOUNDARY;invalid->TP.BLOCKED | none | stop | Validate captured rows; check supplied profile keys for explicit complete creation without a section whitelist after Core live schema validation |
| CUSTOM_CONTENT_ITEM | Content Item | CUSTOM_CONTENT_ITEM.VALIDATE_COMPLETE_SET | step | 1 | validate_input | valid->CUSTOM_CONTENT_ITEM.EXECUTION_BOUNDARY;invalid->CUSTOM_CONTENT_ITEM.BLOCKED | none | stop | Validate captured rows; check supplied profile keys for explicit complete creation without a section whitelist after Core live schema validation |
| CUSTOM_CONTENT_ITEM_TRANSLATION | Content Item Translation | CUSTOM_CONTENT_ITEM_TRANSLATION.VALIDATE_COMPLETE_SET | step | 1 | validate_input | valid->CUSTOM_CONTENT_ITEM_TRANSLATION.EXECUTION_BOUNDARY;invalid->CUSTOM_CONTENT_ITEM_TRANSLATION.BLOCKED | none | stop | Validate captured rows; check supplied profile keys for explicit complete creation without a section whitelist after Core live schema validation |
| CUSTOM_CONTENT_ITEM_RATING_DESCRIPTION_TRANSLATION | Content Item Rating Description Translation | CUSTOM_CONTENT_ITEM_RATING_DESCRIPTION_TRANSLATION.VALIDATE_COMPLETE_SET | step | 1 | validate_input | valid->CUSTOM_CONTENT_ITEM_RATING_DESCRIPTION_TRANSLATION.EXECUTION_BOUNDARY;invalid->CUSTOM_CONTENT_ITEM_RATING_DESCRIPTION_TRANSLATION.BLOCKED | none | stop | Validate captured rows; check supplied profile keys for explicit complete creation without a section whitelist after Core live schema validation |
| CUSTOM_CONTENT_ITEM_RELATIONSHIP | Content Item Relationship | CUSTOM_CONTENT_ITEM_RELATIONSHIP.VALIDATE_COMPLETE_SET | step | 1 | validate_input | valid->CUSTOM_CONTENT_ITEM_RELATIONSHIP.EXECUTION_BOUNDARY;invalid->CUSTOM_CONTENT_ITEM_RELATIONSHIP.BLOCKED | none | stop | Validate captured rows; check supplied profile keys for explicit complete creation without a section whitelist after Core live schema validation |
| CUSTOM_TALENT_PROFILE_TRANSLATION | Talent Profile Translation | CUSTOM_TALENT_PROFILE_TRANSLATION.VALIDATE_COMPLETE_SET | step | 1 | validate_input | valid->CUSTOM_TALENT_PROFILE_TRANSLATION.EXECUTION_BOUNDARY;invalid->CUSTOM_TALENT_PROFILE_TRANSLATION.BLOCKED | none | stop | Validate captured rows; check supplied profile keys for explicit complete creation without a section whitelist after Core live schema validation |
| CUSTOM_TALENT_MODEL_PROFILE_EXTRA_INFORMATION_TRANSLATION | Talent Model Profile Extra Information Translation | CUSTOM_TALENT_MODEL_PROFILE_EXTRA_INFORMATION_TRANSLATION.VALIDATE_COMPLETE_SET | step | 1 | validate_input | valid->CUSTOM_TALENT_MODEL_PROFILE_EXTRA_INFORMATION_TRANSLATION.EXECUTION_BOUNDARY;invalid->CUSTOM_TALENT_MODEL_PROFILE_EXTRA_INFORMATION_TRANSLATION.BLOCKED | none | stop | Validate captured rows; check supplied profile keys for explicit complete creation without a section whitelist after Core live schema validation |
