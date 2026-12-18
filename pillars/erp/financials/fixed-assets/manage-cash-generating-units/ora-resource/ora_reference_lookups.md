# Reference Lookups

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_cgu_book | Selected-book scope before identity classification | Exact target and requested asset BookTypeCode; a display name requires explicit resolution to the code | Delegate to erp.financials.fixed-assets.manage-asset-books, using its resolve_asset_book_existence read-only BOSS route and only its declared export fallback | Exact book code, existence and permitted reference evidence; do not collect unrelated book defaults | Resolve one exact code in the current target under the owning skill's coverage rules; this task verifies the book, not equality of a proposed new book definition | Verified BookTypeCode, book_exists=true, exact_match_count=1 and target-bound coverage evidence | Missing selection returns input pending. Complete zero matches returns book_exists=false. Multiple matches, failed retrieval or incomplete paging returns unverified, never true. Do not create a book or substitute one |
| resolve_cgu_existing | Before create/update/compare and parent read-back | Exact target, requested CashGeneratingUnit and selected BookTypeCode or explicit null-book scope | Complete populated FA_MANAGE_CASH_GENERATING_UNITS export through shared.setup-export.task-level-export | Task/target, completion and coverage; CGU name, book, Description, raw DisabledFlag and mapped business state | Apply Existing CGU Resolution and Operation Classification | Exact existing row, confirmed absence, field differences and coverage evidence | Incomplete or failed retrieval is unverified; multiple exact matches block; a template never proves absence |
| resolve_cgu_package | Before package preparation and on final artifact validation | Exact task/target, approved change set, fresh same-task template and immutable artifact supplied by the parent | Template/spec for FA_MANAGE_CASH_GENERATING_UNITS through shared.setup-export.task-level-export; inspect parent-supplied package under the parent workflow | Current metadata, package members, ordered headers, encoding/BOM, supported fields, keys, status datatype and final hash | Apply Current FSM Contract and Status Mapping; compare the immutable artifact against the approved delta | Verified serialization contract, row scope and immutable fingerprint | Missing or incompatible metadata, wrong target/task, unsupported field or unsafe package blocks; no guessed CSV contract |

## Existing CGU Resolution

Require a successfully completed same-target populated task export, downloaded
FileContent, valid metadata and complete accessible task scope. Record criteria
and coverage; default to unfiltered task data when a filtered export cannot
prove the requested exact identity. The VM exporter requests criteria for FA_BOOK;
this does not establish a portable caller filter contract. Use only criteria
supported by the current exporter and metadata.

Match CashGeneratingUnit plus BookTypeCode exactly. A blank/null BookTypeCode
is its own unassigned scope; never treat it as a wildcard or match a same-name
unit in another book. Preserve case and null distinctions. Index every requested
row and reject duplicate or ambiguous identities. A complete successful data
export with no exact match establishes absence only in its verified accessible
scope. A failed export or a template with no data rows does not.

CashGenUnitEO defines the unique AltKey as CashGeneratingUnit and BookTypeCode;
CashGenUnitVO exposes AltKey_CashGenUnit. CashGenUnitAMImpl.importData calls
updatePrimaryKeysInXML with that alternate key before MigratorHelper.readXML.
Consequently a create can affect an existing business key unless checked first.

## Operation Classification

| Situation | What Happens |
|---|---|
| Create and exact identity absent | New candidate; continue with defaults and design checks |
| Create and complete requested/defaulted effect already matches | Verified no change; no package or import |
| Create conflicts with an existing identity | Report exact differences; require explicit update intent |
| Explicit update and exact identity exists | Update candidate for supported non-key fields; use omitted-value handling from ora_defaulting_rules.md |
| Explicit update and exact identity absent | Block; never silently create |
| Validate/compare only | Return requested-field differences and evidence without a package or mutation; comparison completion does not mean equality |
| Rename or book reassignment | Unsupported identity change; do not present it as an in-place update |

Apply Standard Defaults to the comparison candidate when Create omits status.
Compare optional omitted-create fields according to their declared defaulting
rule; do not declare equality from name/book alone. Compare all fields in the
requested effect, including status and Description when applicable. For omitted
update fields, retain the verified exact current state.

## Current FSM Contract

Source migration business object FA_CASH_GEN_UNITS exports its service view
while excluding CashGeneratingUnitId and standard audit/version fields. Its
business attributes are BookTypeCode, CashGeneratingUnit, Description and
DisabledFlag. The service XML/XSD and table definition are not CSV templates.
Derive actual CSV filenames, exact ordered headers, required members and field
types from the fresh same-task target template; preserve its metadata and
encoding. Do not invent filenames, copy another task's contract, or align XML
attribute types to CSV columns by position. Identify the parent member through
metadata mapping to the CGU business fields; block contradictory mappings.

Only requested CGU delta rows belong in the artifact. Keep any required unused
members header-only when the actual template requires them. Extra fields in a
new target contract require verified mapping before authoring values. The
reviewed service is annotated Deprecated / Discoverable but Not Supported;
its code is evidence for FSM behavior, not authorization to call SOAP directly.
The reviewed BOSS object exposes public reads with module-scoped writes; it
likewise does not authorize a BOSS write for this task.

## Observed FSM File Contract

Verified from a completed same-task template export in CPTCXCSQY-PKCE on
2026-12-02, target release 11.13.27.01.0. Refresh the template for each live
package; this structural evidence does not establish existing CGU state.

| CSV member | Exact ordered header | Metadata types | Encoding |
|---|---|---|---|
| FA_CASH_GENERATING_UNIT.csv | BookTypeCode, CashGeneratingUnit, Description, DisabledFlag | string, string, string, string | UTF-8 without BOM |

The package has exactly that CSV and ASM_SETUP_CSV_METADATA.xml. Its CSV is
header-only. No child, translation, KFF or DFF file is present in this contract.
Keep all four columns in their exact order. The metadata business object is
FA_CASH_GENERATING_UNIT; do not derive the CSV filename from the older source
migration name FA_CASH_GEN_UNITS. Metadata declares no field defaults or
required/nullable flags; source validations and explicit business scope remain
necessary. A template cannot prove importer defaults, blank-clearing behavior
or existing-record absence.

## Status Mapping

The physical field is DisabledFlag, not EnabledFlag. In CashGenUnitPVO,
findByDisabledFlag accepts null or N for selectable units. Therefore business
Enabled=Yes maps to logical DisabledFlag=false and storage N; Enabled=No maps
to logical true and storage Y. Never serialize EnabledFlag as a new column.
The service XSD exposes a nullable boolean, while the entity uses BooleanYN.
The verified FSM contract declares DisabledFlag as string: serialize N for
Enabled=Yes and Y for Enabled=No. Do not write the boolean text true/false into
this string field. Recheck the field type on future target templates; do not
assume the service XSD defines CSV serialization. A null existing flag
must retain its raw value when no status change was requested, even though its
selectable-state meaning is enabled.

## Parent Read-Back Criteria

After terminal import success, the parent uses a fresh same-task data export
and this exact-identity resolver. Require exactly one matching CGU; compare
book/null scope, name, Description and status against the approved design.
Compare status both by business meaning and the contract's normalized physical
representation, retaining intentional nulls. Return precise differences; an
accepted import alone is not a verified CGU.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CGU.RESOLVE_REFERENCES | decision | 20 | reference_lookup | resolved->CGU.CHECK_DEPENDENCIES;missing_input->CGU.REQUEST_REFERENCE_INPUT;unverified->CGU.HANDLE_ISSUES | CGU.VALIDATE_INPUT | stop | Run resolve_cgu_book for selected-book scope and resolve_cgu_existing; no book lookup for explicitly unassigned scope. |
| CGU.CLASSIFY_OPERATION | decision | 40 | evaluate_result | change->CGU.APPLY_DEFAULTS;unchanged->CGU.MATCHED;comparison_complete->CGU.MATCHED;conflict->CGU.HANDLE_ISSUES | CGU.CHECK_DEPENDENCIES | stop | Apply Operation Classification to complete exact-identity evidence. |
| CGU.CHECK_ARTIFACT | decision | 70 | reference_lookup | verified->CGU.FINAL_READINESS;unavailable_or_invalid->CGU.HANDLE_ISSUES | CGU.ENFORCE_DESIGN | stop | Run resolve_cgu_package on the parent-prepared artifact and current task metadata. |
