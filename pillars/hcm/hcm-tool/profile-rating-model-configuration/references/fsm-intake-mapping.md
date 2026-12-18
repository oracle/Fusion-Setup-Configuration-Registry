# Rating Model intake to FSM

First apply [FSM preparation and submission](fsm-preparation-and-submission.md)
for input classification, native-template acquisition and the Core handoff.

The intake workbook describes a model and its scale. It is not a Data Loader
workbook. After its requirements validation passes, use the local builder below
with the selected task's verified, header-only FSM template export. Do not ask
the user to fill technical grouping keys or repeat the model date on every row.

```sh
python3 scripts/profile_rating_model_fsm.py build \
  --input completed-rating-model.xlsx \
  --template verified-rating-model-template.zip \
  --template-sha256 <recorded-export-sha256> \
  --environment <selected-environment-alias> \
  --output rating-model-fsm.zip \
  --report rating-model-fsm-mapping.json
```

Use new output paths. `--dry-run` validates and reports without writing files.
In FSCR Plus, invoke this same command through `FSCR_RUNTIME_HELPER skill`;
the host supplies the selected environment and confines source/output paths.
The helper performs no authentication, network requests, export or import.

## Mapping version 1

| Intake | Native FSM value |
|---|---|
| Model code | `RatingModelCode`; model `GroupingKey` |
| Model code and level code | Level `GroupingKey`, joined in that order by a comma; CSV quoting preserves the comma |
| Model effective start/end dates | `DateFrom`/`DateTo` on the model and every new level; absent end date stays blank |
| Model name and description | `RatingName` and `RatingDescription` |
| Level name, short description, full description | `RatingDescription`, `RatingShortDescr`, `ReviewRatingDescr` |
| Numeric rating, review point and range | `NumericRating`, `ReviewPoints`, `FromPoints`, `ToPoints` |
| Direct Compensation distribution values | `DistributionThreshold`, `MinRatingDistribution`, `MaxRatingDistribution` |
| `en`, `en-US`, or `US` | Explicit US English model/level translation rows with `Language=US`, `SourceLang=US` |
| Parent relationship | The template's qualified parent-code columns and the unqualified model/level code fields |

`ViewInstanceName` is `RatingModel`, `RatingLevel`,
`RatingModelTranslation`, or `RatingLevelTranslation` for its respective member.
Translation rows carry the same identity grouping keys as their base rows.
Leave surrogate IDs blank: the migration service resolves model and level codes.
Never copy a surrogate ID from a different environment.

Date inheritance is this intake's explicit construction rule for one complete
scale, not a claim that the server defaults missing dates. English `en` is
normalized to US English for this mapping, not inferred as the tenant's locale.
Both decisions appear in the mapping report and final review. The model's
non-base-language Translations sheet may be empty; the builder still emits
native base-language translation rows from the supplied names/descriptions.

Version 1 supports one new model with two or more levels, the mapped numeric,
review/range and direct-distribution fields, and US English. Category-based
models, explicit translation records, other languages and per-level date
overrides stop with a specific mapping limitation; they are never dropped.
These limits concern this builder, not the ability of FSM to import those data.
Use a separately verified owning-skill mapping for those configurations.

## Level order

Preserve the reviewed input row order in base and translation CSVs. The report
records ordered level codes under `mapping.levelOrder`. Compare them to the
original intake before approval; normalization must not silently reverse a
best-first scale. `sequence` is intake order, not a mapped native field. CSV row
order does not establish Fusion display order. Leave unspecified numeric values
blank; never generate scores solely to force sorting. See the
[workbook order contract](profile-rating-model-requirements-workbook.md#rating-scale-labels-and-order).

## Compatibility and validation

The builder checks the task, environment, completed export, SHA-256, member set,
CSV columns, XML hierarchy and attribute types. A header-only template is
expected; populated exports are rejected to protect existing rows. It preserves
the original metadata bytes and all six CSV members, including empty optional
members. For the empty category-translation member, both verified native key
layouts are supported: `Name,CategoryId` and
`CategoryId,RatingModelId,CategoryId1`. The qualified parent keys, XML hierarchy,
attribute/header agreement and types remain mandatory. Neither layout enables
category generation. Unknown template shapes require a reviewed mapping update.

The report binds the input, template and generated package by SHA-256 and records
row counts and derivations. `prepared` means local package construction only.
Continue through `shared.validation.setup-data-validator`, the owning task's
`generated_configuration` rules and Core preparation. Keep design, reuse and
dependency checks. Do not relabel the generated package as a supplied native
source to skip them. Only Core's live immutable preview and authenticated human
approval can authorize import. Test mode stops before upload/import.

## Mapping evidence

Verified against the Rating Model migration service and the native task CSV
contract. Source paths below are relative to `fusionapps/hcm/`, inspected at
`FUSIONAPPS_HWM2610_LINUX.X64_261010.1451`; this is source evidence, not a claim
that a target runs that exact build. Runtime template-shape checks constrain its
use on a target; import acceptance and installed-language support remain live
validation responsibilities.

- `components/hcmCoreSetup/profiles/contentLibrary/ratingModelService/src/oracle/apps/hcm/profiles/contentLibrary/ratingModelService/view/RatingModelVO.xml`:
  `RatingModelId` resolves through `RatingModelCode`; child accessors establish
  `RatingLevel` and `RatingModelTranslation`.
- The sibling `RatingLevelVO.xml`: `RatingLevelId` resolves through
  `RatingModelId;RatingLevelCode`; `RatingModelId` recursively resolves through
  `RatingModelCode`. Its translation accessor is `RatingLevelTranslation`.
- The sibling `RatingModelTranslationVO.xml` and `RatingLevelTranslationVO.xml`:
  the same code-based identity resolution, native `Language` and `SourceLang`,
  and the corresponding name/description fields.
- `components/hcmCoreSetup/common/core/publicModel/src/oracle/apps/hcm/common/core/logicalrow/LogicalRow.java`:
  `setInternalGrpKey()` calls `getAltKeyValuesAsString(..., false)`;
  `getAltKeyValues` joins resolved values with commas. The `false` argument
  excludes date and language suffixes.
- `components/hcmCoreSetup/common/core/publicModel/src/oracle/apps/hcm/common/core/helper/KeyHelperUtils.java`
  and `KeyHelperContext.java`: recursive surrogate dependencies preserve bind
  order; model identity precedes level code.
- `components/hcmCoreSetup/common/core/publicModel/src/oracle/apps/hcm/common/core/util/HcmUtils.java`:
  `getSurrogateAttrNames` excludes language and date attributes.
- `components/hcmCoreSetup/profiles/contentLibrary/protectedModel/src/oracle/apps/hcm/profiles/contentLibrary/protectedModel/entity/RatingModelEO.xml`
  and `RatingLevelEO.xml`: `DateFrom` is required and uses `java.sql.Date`.
- [Oracle Fusion language mapping](https://docs.oracle.com/cd/E36909_01/fusionapps.1111/e15524/ui_localize.htm):
  the language-tag table maps `en-US` to native `US`. This detailed table is
  legacy 11g documentation; the current cumulative HCM documentation's
  [translation editor guidance](https://docs.oracle.com/en/cloud/saas/human-resources/faigh/configure-labels-for-standard-document-type-attributes.html)
  still identifies the US source language. Neither proves a target's installed
  languages. Current cumulative HCM/Talent documentation and 26D readiness were
  checked on 2026-11-10; no newer detailed language-code mapping was found.
