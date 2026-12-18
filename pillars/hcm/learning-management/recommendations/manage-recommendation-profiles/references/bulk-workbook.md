# Linked recommendation workbook

Prepare the business template through the [customer download flow](#customer-download-flow)
to capture multiple independent creation requests and withdrawal requests. This
is a local business intake template, not a registered loader sample or a live
execution route. The task's current release boundary still applies.

## Customer download flow

When a user requests the workbook, run
`scripts/recommendation_workbook_download.py` for the current initialized project.
This is the ordinary delivery entry, including requests for the standard filename
`recommendation_profiles_template.xlsx`. The static file under `templates/` is
an offline maintainer seed, not the customer download.

The selected read-only route uses the active project Run Book origin, verifies
it against Core's configured environment, and resolves the current principal
through Core selfDetails (Username only). Apps Common Lookups/Core REST then
reads the exact Category, Recommend as and Priority lookup types and every code
page, including enabled/effective dates. It excludes disabled and out-of-date
codes, requires unambiguous available choices, and generates all three lists
together with the purpose-dependent Selections Choice list. It rechecks the
principal and project binding before returning a download. No profile privilege,
load approval or completed prevalidation is implied by these lookup reads.

```sh
python3 scripts/recommendation_workbook_download.py \
  --project <repository>/project/<current-project> \
  --runtime-directory <private-directory-linked-to-bundled-node-modules> \
  --node <bundled-node-executable> --product-date <current-target-business-date>
```

Use `--dry-run` to check the local route without authentication or live requests.
The live result must say `status: ready`; link only its returned `artifact`,
whose basename is always `recommendation_profiles_template.xlsx`. Each request
creates a new private project artifact and lookup export. Register the receipt,
workbook and snapshot in the project artifact index, record the skill run and
token usage. Never offer a generic or old copy when preparation is blocked.
Resolve the Core access, project binding, lookup or runtime dependency, then
prepare a new copy. Authentication remains owned by Core.

The workbook contains a snapshot of choices at preparation time and makes no
network calls when opened. Standard preparation never replaces the tracked seed
with environment data. Existing input/preparation and load gates still apply.

## Workbook contract

| Sheet | Input |
|---|---|
| Start here | Instructions and inclusion rules |
| Profiles | One parent per local Profile key; Include Yes selects it |
| Selections | Resources or recommenders linked by Profile key |
| Audiences | Existing audience references linked by Profile key |
| Matching rules | Six independent Yes/No/blank controls linked by Profile key |
| Withdrawals | Independent Request key, Include, recommendation reference, reason and optional comments |
| Field guide | Required information, defaults and optional values |
| Choices | Known local choices; availability requires current provider confirmation |

Headers occupy row 5 and input starts at row 6. Columns may be reordered and rows
may be added. All examples have Include No. Child rows inherit parent inclusion.
Do not add an Include column to child sheets. Separate profiles are never combined
into a resource/audience cross product.

Keep keys and references as text. Date cells must contain calendar dates without
a time component; YYYY-MM-DD text is also accepted. Formula/error cells in input
columns and numeric identifiers are rejected. Blank rows and the exact explanatory
headers `Explanation` and `Instructions` are ignored. Other populated columns
produce findings. A formula in Include cannot silently exclude a request.

Duplicate selected parents and ambiguous keys spanning selected/excluded parents
are blocked. Identical selection/audience children collapse with all original row
positions retained. Conflicting matching rows block that profile. Orphan rows
remain visible as unassigned issues; correct them before mapping the proposal.
Other invalid profiles retain their findings while valid siblings remain visible.

The reader accepts only XLSX with the eight defined sheets, no macros, embedded
objects, external connections or links. Supported bounds are 20 MiB compressed,
80 MiB expanded, 10,000 physical rows and 100 columns per sheet. These are local
reader limits, not Fusion limits. Input is read once; the byte fingerprint binds
the proposal to that exact workbook, operation context and supplied defaults.

From the task directory, with `openpyxl` installed:

```sh
python3 scripts/recommendation_bulk.py --input private-input.xlsx \
  --operation-date YYYY-MM-DD --time-zone Area/City --dry-run
```

The output contains private business references. Do not persist it in tracked
source files. `local_ready` describes input validity only. `liveReady` is always
false. Zero selected requests produce no executable proposal.

## Dropdowns and compatible selection labels

Template version 1.1 uses **Selection purpose**. Choose **Specific resource** to
supply Resource type and Reference, **Automatic resource scope** to supply only
Resource type, or a recommender purpose to supply only Choice. Choice offers the
corresponding resource, objective or work-system recommender list. Clear an old
Choice when changing purpose; Excel validation cannot clear existing values.
The parser independently rejects invalid combinations and pasted values.
Legacy **Kind** headers and **Resource type** purpose values remain accepted.
Providing both header aliases is rejected even if one column is blank.

Lists are worksheet-backed and cover rows 6–1000. Copy validation to appended
rows beyond that range. Maintainer-only generic copies deliberately leave Category,
Recommend as and Priority unresolved, with visible instructions. Customer
downloads always use current environment preparation above. Blank
Priority remains optional; automatic profile categories derive from selections.
A workbook does not refresh itself or call REST when opened.

Maintainers can rebuild locally using the bundled artifact runtime. Link the
bundled node_modules into a private scratch directory, then run:

```sh
node scripts/build_recommendation_workbook.mjs <task-directory> <scratch-directory> \
  --output <new.xlsx> --dry-run
```

Remove `--dry-run` to generate; add `--preview` for rendered PNGs in scratch.
Existing output files are never overwritten. The reusable template must contain
no customer-specific lookup snapshot. To build a target-specific copy, supply
`--choices-json <private.json> --expected-origin <https-origin>` plus
`--expected-principal <binding> --product-date YYYY-MM-DD`. The builder performs
no network requests. The owning routed lookup workflow supplies evidence:

```json
{
  "origin": "https://target.example",
  "principal": "verified-principal-binding",
  "product_date": "YYYY-MM-DD",
  "observed_at": "timezone-aware-current-timestamp",
  "source_reference": "qualified-provider-artifact-reference",
  "choices": {
    "Category": {"lookup_type": "ORA_WLF_RECOM_CATEGORY", "complete": true, "choices": [{"code": "provider-code", "meaning": "provider-meaning"}]},
    "Recommend as": {"lookup_type": "ORA_WLF_RECOM_ATTR_LOOKUP", "complete": true, "choices": [{"code": "provider-code", "meaning": "provider-meaning"}]},
    "Priority": {"lookup_type": "ORA_WLF_RECOM_PRIORITY", "complete": true, "choices": [{"code": "provider-code", "meaning": "provider-meaning"}]}
  }
}
```

Evidence must be complete, unambiguous, target/principal/date-bound and at most
ten minutes old at generation, following the Learning Assignment copy pattern.
This is an input freshness guard, not authentication of caller-supplied JSON.
The owning provider still checks enabled/effective/applicable options and current
lookup metadata. Follow the selected project workflow and Apps Common Lookups;
never turn this builder into a private REST client. All values are revalidated
during preparation and before any load. Generation is not live readiness.

## Audience options and matching guidance (version 1.2)

On Audiences, choose Method first. **Person-list handling** applies only to
Person number list and Person email list. Choose **Keep as file** for the
existing `native_file` path (exact `file:` reference and current qualification
required), or **Expand to individual people** for `expanded_people`. Legacy
Representation headers and raw internal values remain accepted.

**Saved-list verification** applies only to Worker assignment filtered list.
**Use saved-list checks** maps to `native`; **Verify list members** maps to
`strict`. Blank retains strict semantics. Neither choice bypasses access,
eligibility or current evidence checks. Legacy Audience assurance headers and
raw values remain accepted. Leave advanced fields blank for other methods and
never fill both on one row. Clear old values when changing Method; Excel does
not clear them automatically, and pasted values still undergo parser checks.

**Recipient notes (not available for upload)** is a grey, unavailable input.
Leave it blank. The old Notes to recipients header is still readable. Supplied
notes are preserved for review but block the bounded mapper; they are never
silently dropped or substituted for administrator Comments. The empty-list
Excel validation is an entry aid, not enforcement against pasted content.

Matching is conditional: current/career role gaps can use all six switches;
Skills being developed and Manager-assigned skills can use only Curated
outcomes, Search resource catalog and Skill synonyms. Popularity/trending
profiles must leave matching blank, including instead of No. Specific and
objective/work-system profiles should have no matching inputs. Mixed-profile
switches apply only to eligible recommender selections; existing resource and
feature restrictions remain authoritative. See the expanded Field guide for
examples and the Learning Topics/Official Communities boundary.

The workbook retains eight sheets, headers on row 5, inputs from row 6, and no
default-selected requests. The legend, field-specific instructions and review
checklist help prepare inputs; they do not grant load approval or live readiness.
Both old and new labels normalize to the existing internal values. Duplicate
aliases for the same semantic header are rejected, even if one column is blank.

## Bounded Data Loader mapping

`recommendation_mapping.py` accepts private JSON containing `assessment` (the
workbook assessment) and `evidence` (reference mappings keyed by profile key).
The evidence must bind to the proposal fingerprint, target environment, operation
context and each exact profile unit fingerprint. It is still supplied evidence;
the local helper cannot authenticate its source or confirm target freshness.

This slice maps specific Learning Items, one or more resources, supported ID-based
audiences, attribution/category lookup codes, processing rule, dates, Summary and
optional Priority and Recommendation Comments. Normal creates omit generated profile numbers/IDs. Parent and
child rows share the local import key. It reuses the existing technical contract
and column-selection helper; Core owns registered templates, workbook generation,
approval, submission and receipts.

Each supplied resource/audience mapping must match its exact input and resolve to
a unique positive decimal-string ID. Supplied date transport values must preserve
the requested calendar day at midnight in the stated environment timezone. This
check does not qualify Fusion's actual date semantics. No timestamp is guessed.

Automatic popular/trending Learning Items also have a bounded local mapping.
Use `lookups.recommenders` as exact meaning/code pairs for every selected
recommender, and `resources` rows containing the exact Resource type input plus
`objectCategory: LEARNING_ITEMS`. Omit item IDs and the specific-profile category
lookup. Codes must be distinct; source evidence remains supplied, not authenticated.
Supported ID-based audiences and exact Analysis report names can be mapped.

Automatic gap/skills Learning Items have local mappings for all six switches
when explicit/default effective values and source bases are supplied; see
[local preparation](local-preparation.md). Additional resource types, objectives,
Career Roles and person-list/Analysis inputs have the bounded contracts in
[additional profile mappings](variant-mapping.md). Notes to Recipients and
unqualified combinations remain blocked. No meaningful input is dropped.
Each valid profile gets a separate local candidate. A candidate is not an approved
combined load, current template check or permission to call Fusion.

```sh
python3 scripts/recommendation_mapping.py --input private-mapping.json --dry-run
```

Changed workbook/context/defaults require a new proposal fingerprint. Changed
profile intent requires new reference evidence and a new candidate fingerprint.
Do not reuse an earlier approval or replay a parent after an uncertain receipt.
Use the selected route's correlated identity recovery and independent complete
root/child readback before claiming persistence or starting dependent work.

## Individual withdrawal planning

First qualify the independent [exact target contract](withdrawal-targets.md).
Missing target details produce a targeted question before a read; ambiguous or
conflicting rows remain explicit failures. Keep the original request key and
source rows when a confirmed reference becomes a typed number/ID selector.
Target resolution is independent of reason selection and New/Read eligibility.

`recommendation_withdrawal_plan.py` accepts the workbook assessment and supplied
snapshot evidence. It checks exact targets, unique enabled reason matches and
only `ORA_WLF_RECOM_STATUS_NEW` / `ORA_WLF_RECOM_STATUS_READ`. The planner and
conditional design guard share `recommendation_withdrawal_eligibility.py`.
Supplied meanings must agree with recognized codes; they cannot translate an
unknown code or older label into an eligible state. Numeric ranks, case/whitespace
normalization and generic terminal/nonterminal classifications are not used.
Engaged, Not Interested, Withdrawn, InView and Viewed are excluded. It also excludes stale
request fingerprints. Identical target/reason/comment requests collapse with source
traceability; conflicting duplicates block the target. Already-withdrawn records
are reported without another action, while preserving eligible candidates
from a mixed batch. Optional comments remain separate.

For conversational withdrawal intake, offer an optional comments prompt once
after the reason is selected: “Optional withdrawal comments: enter the exact
comment to save, or choose Leave comments blank.” Use
`recommendation_withdrawal_fields.comments_intake` to capture the answer.
An explicit `leave_blank` decision omits `comments` and `statusChangeComments`
entirely; do not send an empty string, null, a default comment or the option label.
Already supplied comments are preserved exactly without asking again. Retain the
decision with the current request so a follow-up does not prompt again. A known,
qualified required-comments policy still requires comments; unknown policy is
kept unverified rather than inferred from nullable metadata. The prompt and answer
do not confer reason validity, execution readiness or approval.

Each resolved target retains its status eligibility separately from reason or
execution readiness. A New/Read result can still be blocked by a missing reason;
status eligibility never authorizes an action. Missing or malformed status values
fail closed. A supplied observation is not proof of current live state.

```sh
python3 scripts/recommendation_withdrawal_plan.py --input private-snapshot.json --dry-run
```

A candidate is not an authorized or race-safe action. Status mappings, freshness
and reason evidence remain unverified assertions. The helper never constructs an
endpoint or mutation payload. A supported protected action, fresh status/reason
checks, exact approval and per-record readback are still required. Do not substitute
profile cancellation, a generic active-status allowlist or unprotected GET/PATCH.
