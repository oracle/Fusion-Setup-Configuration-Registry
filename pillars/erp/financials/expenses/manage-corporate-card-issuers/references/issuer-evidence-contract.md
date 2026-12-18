# Issuer create validation and evidence contract

## Execution boundary

These task helpers are offline validators. They do not perform OAuth, call a
service, grant privileges, approve imports or establish that a source is trusted.
Use the routed core/shared services to obtain evidence. `sourceRef` must point
to their retained, reviewed project evidence, never a customer-supplied claim or
an invented receipt. Do not mark `complete` or `visibilityConfirmed` true merely
because an HTTP request succeeded. Review grants, filters and every page first.

The current mode is **new issuer with one or more new sites**. Party/site
collisions block, including an existing party with a different site. The importer
has an additive missing-site branch, but that is a separate scenario requiring
an explicit existing-party contract. Do not silently convert a new issuer request
into it. Existing issuer scalar updates remain unsupported.

## Input preparation

`prepare_issuer_inputs.py input --dry-run` reads a canonical JSON design, JSON
array of rows, or CSV table. It requires an explicitly selected `--sheet` for XLSX.
Use `--mapping columns.json` for reviewed source-column to canonical-field mappings,
or `--cells cells.json` for a form, e.g. `{"PartyName":"B9","Country":"B11"}`.
A form map must cover every requested issuer field. Fields belonging to payments
or company accounts stay in separately recorded pending scope, never silently
ignored. Table columns must all map to supported fields. JSON duplicate keys,
duplicate headers/mappings, uneven rows, numeric/date/Boolean cells and workbook
formula/error cells are rejected. Enter identifiers/postal codes as text; do not
attempt to recover lost leading zeros. No workbook is modified by the reader.
XLSX requires `openpyxl` from the approved workspace runtime; JSON/CSV uses only
the standard library. Free text remains agent-assisted: preserve the original,
prepare explicit structured data, then review the preview.

Use `--value-map codes.json` only for reviewed exact mappings, e.g.
`{"Status":{"Active":"A"},"Country":{"USA":"US"}}`. Every mapping is
reported. It does not establish country membership. No trimming, fuzzy matching,
identifier generation, locale guessing or implicit business default occurs.
Optional blank table cells are omitted; explicit JSON empty strings are preserved.
`--output` creates a new design and refuses overwrite. `--dry-run` writes nothing.

`check_issuer_inputs.py design.json --dry-run` and every adapter normalization,
build and semantic validation use the same mandatory checker. It enforces the
18-field allowlist, nonblank text identities/name/country/status, address input,
A/I/M enum, territory-code shape, safe text, known precision ceilings, and
cross-row party/site consistency. Country alone is not an address; exact required
components are tenant-dependent. The source-derived fallback site name is
`EXM_PARTY_SITE_` plus PartyName; an overlength fallback requires an explicit name.

EO Precision observations (PartyEO PartyNumber 30, PartyName 360,
CreatedByModule 30; PartySiteEO PartySiteNumber 30 and PartySiteName 240) support
conservative character upper bounds: exceeding them is invalid under either byte
or character semantics. They do **not** establish the deployed length unit. Exact
limits/units for every supplied field remain source-qualified reference inputs.
Never infer lengths from exported sample values or silently truncate Unicode.
The effective site name (explicit input or the source-backed fallback) always
requires its own target limit and unit. Validate its actual UTF-8 bytes for byte
limits; the party-name limit does not qualify the generated site name. The
original design, address receipt and approval hashes remain unchanged.

## Required preflight evidence

Run `check_issuer_readiness.py preflight` with `--template`, `--baseline`,
`--blueprint`, `--requirements`, `--candidate`, `--evidence`, `--environment`,
`--base-url` and optional `--report`. The adapter contract defaults to the adjacent
`e2e-adapter.json`. `--dry-run` writes no report. Reports refuse overwrite.
The validator reruns exact package validation and binds all five artifact hashes.
`PASS` is validation only; core still owns Task Hook and immutable-package approval.

Evidence is a JSON object containing:

- `environment`, `baseUrl`: exact active workflow environment and HTTPS origin.
- `designSha256`: `issuer_validation.design_digest(design)`, also emitted by intake.
- `capturedAt`: timezone-aware actual collection time. Default maximum age is one
  hour; `--max-age-seconds` allows an explicit 1..86400-second execution policy.
  Never refresh this timestamp without re-collecting the evidence. For a composite
  snapshot use its oldest collection time. Future, stale or mismatched evidence blocks.
- `sourcePackages`: exactly `templateSha256`, `baselineSha256`, `release`,
  `exportEnvironment`, taken from the actual current source artifacts and their
  collection receipts. Values must match the files and metadata. The collection
  receipt must establish that the export environment belongs to the selected target.
- `authorization`: actual `principal`, `runbookId`, `sourceRef` and verified Boolean
  `identityVerified`, `readVisibilityVerified`, `importPrivilegeVerified`,
  `runbookActive`. These describe existing core checks; this helper cannot grant them.
- `createStatuses`: source-qualified `allowed` list and `sourceRef`. A/I/M enum
  membership alone is insufficient to qualify a merged-status create.

Each collection below has `scope`, `complete: true`, `visibilityConfirmed: true`,
a nonblank `sourceRef`, and `pages`. Each page contains `items`, integer `offset`,
integer `count`, and Boolean `hasMore`. Offsets start at zero and advance by item
count; all intermediate pages have `hasMore: true`, the final page false. Even an
empty result needs a final page with zero count. Never fill missing response
metadata by assuming completeness. Normalized collections may combine reviewed
query results, but provenance must retain their original scopes and pagination.

| Collection | Exact sorted scope | Required item fields / behavior |
|---|---|---|
| `parties` | Unique requested PartyNumber strings | `PartyNumber`; any existing match blocks new-issuer mode. Zero matches require verified read visibility. |
| `sites` | Unique requested PartySiteNumber strings | `PartySiteNumber`, owning `PartyNumber`; any match blocks. Search must cover ownership globally for those numbers, not only the proposed party. |
| `countries` | Unique requested Country strings | One `Country`, `enabled: true`, `requiredFields` array of supported address fields per code. |
| `fieldConstraints` | Every supplied field name plus `PartySiteName`, including when omitted or blank | One `field`, positive integer `maxLength`, `lengthUnit` (`characters` or `bytes`), `sourceRef`; validate actual UTF-8 bytes when required. |
| `modules` | Unique nonblank explicit module overrides | One `module`, `valid: true` per override. Omitted module overrides do not require this collection. |
| `addresses` | Sorted arrays `[PartyNumber, PartySiteNumber]` | One `targetKey`, exact `rowSha256 = digest(merged row)`, `status: PASS`, `sourceRef` for tenant address/geography validation. A country-code lookup is not this validation. |

The declared party read uses the existing organization GET route. Global site
ownership, country/address rules, exact deployed length semantics and module
validity still require qualified target evidence through the active shared
reference workflow. An unavailable supported resolver is a blocker, not permission
to invent an endpoint, use SQL/browser fallback, or fabricate the table above.
The offline tests use synthetic receipts solely to test evaluator behavior.

## Gate and waiver semantics

CCI.INPUT performs intake/static validation. CCI.REFERENCE collects and evaluates
reference evidence. CCI.DESIGN reruns preflight against the exact candidate and
attaches the result to Task Hook. Re-run after changes or evidence expiry and
immediately before the existing core approval workflow. `BLOCKED` never becomes
`PASS` because an override was requested. A core-authorized nonproduction test
waiver must identify each unresolved reference check, environment, business-design
and candidate hashes, reason and user approval; record it separately through the
existing Task Hook override mechanism. Old test waivers do not apply to new inputs.
Known-invalid input, known collisions, package safety, privilege or approval
failures cannot be relabeled as missing evidence. Production has no test-waiver route.

## Combined post-import verification

Use `check_issuer_readiness.py verify` with the same artifact arguments plus a
fresh `--after-export`. Independent readback evidence uses the same envelope,
`candidateSha256`, `afterExportSha256` and `organizations` collection scoped by
requested party numbers. Each organization supplies PartyNumber, OrganizationName,
Status, PartyId and two complete nested normalized collections:

- `addresses`, scoped `[PartyNumber]`: AddressNumber, PartySiteName, PartySiteId,
  LocationId and every address field (Country, Address1..4, City, State, Province,
  PostalCode). Missing/masked fields are unverified; only observable null/empty
  optional values equal expected blanks.
- `usages`, scoped `[PartyNumber]`: actual PartyUsageCode assignments, including
  CREDIT_CARD_PROVIDER.

Use the GET and child pagination documented in `verification-route.md`; retain
raw core-client evidence and normalize the wrapper only. Do not guess nested
completeness from a bare expanded array. The verifier compares every requested
identity/value, derives the source-backed fallback site name when omitted, and
separately compares all baseline non-audit rows as a multiset against the fresh
FSM export. A new issuer can be omitted from that export because it has no company
account. Independent readback, not an invented export row, closes target checks.
Missing after-export evidence leaves preservation UNVERIFIED.

Preservation excludes `EXM_CC_COMPANY_ACCOUNT.SysDate` only: this is a
nonpersistent, nonupdateable field whose transient expression returns
`new Date(DBTransaction.currentDbTime.time)`. It can change between exports at
database midnight without a setup change. Source: `CardCompanyAccountEO.xml`,
lines 666–670, package `oracle.apps.financials.expenses.creditCard.shared.publicModel.entity`,
source snapshot `FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64`,
reviewed 30-Nov-2026. Keep all business dates, other non-audit values and duplicate
row multiplicity protected; do not remove the field from source artifacts.

Per-target states are VERIFIED, MISSING or CONFLICT. No state authorizes automatic
resubmission. Review terminal job status/logs and any party-only/site-only partial
state through core. Preserve successful rows; prepare a fresh absent-target-only
request and obtain new exact-candidate approval before a retry. Unknown job outcome,
a missing site on an existing party or stale evidence must stop recovery.

## Qualification status

Runtime validation and synthetic cross-country/bulk/boundary/error tests are
separate from live qualification. The earlier controlled issuer/address test
succeeded after alias mirroring and independent readback; it used scoped test
waivers. That does not qualify the new validation release in all tenants, prove
all downstream Fusion rules, or prove live 26.10 compatibility. Before production,
run the no-waiver QA matrix in `validation-contract.json` against the selected
release/environment and complete Expenses/FSCR semantic review.
