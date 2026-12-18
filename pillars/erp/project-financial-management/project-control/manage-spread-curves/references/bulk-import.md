# Bulk native FSM import

One ZIP can contain one or more custom spread curves. One explicit operation applies to every curve: create or update. Mixed-operation packages are refused. All existing per-curve field, date, scale, classification, translation and original-intent rules remain applicable.

For example, these two custom creates use explicit dates, a verified Amount Scale code and ten weights each. Code 1 is illustrative and still requires the declared current lookup evidence; no total-100 restriction applies.

```json
{
  "operation": "create",
  "rows": {
    "PJO_SPREAD_CURVE.csv": [
      {"Name":"Example Front","StartDate":"2030-01-01","RoundingFactorCode":"1","Point1":"10","Point2":"9","Point3":"8","Point4":"7","Point5":"6","Point6":"5","Point7":"4","Point8":"3","Point9":"2","Point10":"1"},
      {"Name":"Example Back","StartDate":"2030-01-01","RoundingFactorCode":"1","Point1":"1","Point2":"2","Point3":"3","Point4":"4","Point5":"5","Point6":"6","Point7":"7","Point8":"8","Point9":"9","Point10":"10"}
    ]
  }
}
```

Include qualified references.amountScale evidence as described in the script inputs. Include references.languages when supplying translations or parentDescriptionLanguage. Child rows use exact PJO_SPREAD_CURVE.Name and Language keys; their order need not match parent order. Every supplied child must belong to a submitted parent, with the established self-source and text-alias rules. Duplicate or case/space-ambiguous identities and cross-parent translated-name collisions block.

A sparse update uses the same column set for every row of each CSV:

```json
{
  "operation": "update",
  "rows": {
    "PJO_SPREAD_CURVE.csv": [
      {"Name":"Example Front","Point1":"11"},
      {"Name":"Example Back","Point1":"2"}
    ]
  }
}
```

Both parents must already exist as exact custom identities in the complete current target baseline. Split different column masks into separate packages. An included blank is refused; omission preserves existing state. No automatic translation insertion, rename, deletion, assignment, retirement or recalculation is enabled by bulk mode.

A business parent Description update requires an explicit top-level parentDescriptionLanguage, resolved to one installed B/I Fusion language code. It applies to every changed parent Description in that request. The selected exact parent/Language translation must already exist in the complete baseline. Preparation moves the requested text to that existing translation's Description and omits Description from the native parent CSV; it records this mapping for review. No translation identity or SourceLang relationship is created or changed. For example:

```json
{
  "operation": "update",
  "parentDescriptionLanguage": "US",
  "rows": {
    "PJO_SPREAD_CURVE.csv": [
      {"Name": "Example Front", "Description": "Updated English description"}
    ]
  }
}
```

US is illustrative and requires current installed-language evidence. The prepared native parent row contains Name only, with an explicit Description delta for the existing US translation. The original request remains the comparison authority. A simultaneously supplied Description for that same parent/Language must match; a different language may have distinct text. Split requests requiring different parentDescriptionLanguage values or incompatible translation column masks. Missing language, a nonexistent target translation or conflicting same-language text blocks the package.

A changed Description submitted directly in the native parent CSV still returns PARENT_DESCRIPTION_HELD, including a matching simultaneous translation: neither the business language choice nor a matching export value binds the importer's session language. Prepare the request through the deterministic translation mapping instead. Create Description and unchanged native parent Description echoes remain supported. For direct TL changes, omit the parent Description column to avoid the conservative native text-alias check.

Preparation retains exact ASM metadata and native create headers; updates emit only the uniform canonical columns and translation rows after any declared parent Description mapping. ISO/native dates normalize on a copy of every request row. Any blocking curve or batch finding prevents generation of the entire archive. Validation does not promise atomic Fusion processing or rollback. Row-level server failures and partial persistence require reconciliation, not automatic replay.

Bulk reports expose parentCount and curveResults; per-curve errors use parentRow, and cross-parent errors use member/row. Shared evidence failures are consolidated with affected parentRows and dependent checks marked Not assessed. A successful complete lookup with no match, ambiguous match and proven uninstalled language remain distinct outcomes.

Use the [owning public Data Loader workflow](../SKILL.md#validate-and-hand-off) after local preparation. Evaluate the exact final immutable archive from verified preflight and return ordered ruleResults bound to finalData.archiveSha256 through core.data-loader.task-hook build-data-load-preview. Core owns approval, archive verification and submission; task helpers start no session or import. For later requested verification, compare a separate approved complete populated export against every requested curve and all retained parent/translation state using the readback helper. Local validity and exported-state comparison do not certify live acceptance.

Every supplied CSV cell must also fit 4000 UTF-8 bytes. This limit applies alongside field character limits; a multibyte description can exceed it before reaching 2000 characters. An oversized value blocks the whole package with its parent, member and field identified.
