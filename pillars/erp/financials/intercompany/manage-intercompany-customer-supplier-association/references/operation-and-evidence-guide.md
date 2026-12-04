# Operation and Evidence Guide

## Intake

Accept conversation, a business table or a native task artifact. Collect intent,
project/environment, legal entity, explicit all-organizations or one-organization
scope, and customer and/or supplier business identity. Ask business questions
only for missing decisions; technical package mapping is the task author's
responsibility. Resolve prerequisites with their owners rather than asking the
business user to invent IDs or CSV metadata.

Illustrative synthetic intake:

| Operation | Legal entity | Organization scope | Customer account number | Supplier number |
|---|---|---|---|---|
| Create | Example Receiving LE | All organizations | 000123 | Omitted |
| Update | Example Initiating LE | All organizations | Preserve existing | SYN-SUP-42 |

These are business inputs, not native CSV headers or target identities. Names
must resolve exactly. An all-organizations choice represents null organization;
do not serialize the words into an organization-name column.

## Operation Decisions

| Request and evidence | Result |
|---|---|
| Create, complete target coverage proves key absent | Continue applicable checks; import still requires verified physical contract |
| Create, key exists with differing requested definition | Show differences and stop; require explicit update intent |
| Update, exact key missing | Stop; no create fallback |
| Update, exact key exists | Merge only explicit changes into complete supported baseline; preserve omitted fields |
| Complete requested definition equivalent | Return no-op, comparison coverage and exclusions; submit nothing |
| Explicit unchanged native roundtrip test | Preserve the original same-environment package and evaluate all applicable assignment checks; do not replace the requested import test with a no-op merely because visible reference values match. Submission still requires Core preview approval |
| Multiple matched keys, ambiguous name or stale baseline | Stop with correction/evidence owner |
| Read requested | Use selected declared read when contract-confirmed, or routed export; disclose coverage |
| Format requested | Routed same-task template export; no populated data unless requested |
| Delete, rename or explicit clear | Unsupported execution contract; stop |

## Acceptance Scenarios

Review these scenarios against the verified physical contract. They are expected
outcomes, not claims that a live target was tested.

| Scenario | Expected result |
|---|---|
| LE name resolves to two identifiers | Block until precise LE identity is supplied |
| Unique exact LE name only | Resolve ID and identifier automatically; do not request an unnecessary identifier |
| Native CSV supplies only LE identifier | Resolve exact identifier through legalEntitiesLOV; do not require LE name input |
| Supplied LE name and identifier conflict | Block instead of silently preferring either input |
| Organization LOV Name differs from organization display name | Treat Name as LE name and IntercoOrgName as organization name; verify linkage correctly |
| Organization lookup has no LegalEntityId field | Verify its LegalEntityIdentifier and Name against resolved LE; do not invent a field/filter |
| Explicit all-organizations scope | Resolve LE and skip organization GET; retain native null scope |
| LOV pages incomplete or repeat without progress | Block uniqueness/absence conclusions and preparation |
| Organization belongs to another LE | Block conflicting reference |
| Organization scope omitted | Request scope; do not default to all organizations |
| Neither customer nor supplier assigned | Reject invalid definition |
| Number has leading zeros | Preserve text; do not normalize to a numeric value |
| Customer number correct but party/description disagree | Block before native fallback can select another account; an authoritatively blank description is valid |
| Supplier number unresolved but same name exists | Block exact-identity preflight; do not rely on name fallback |
| Customer or supplier already used by different LE | Block known cross-LE reuse |
| Duplicate bulk LE/org with different values | Block conflicting rows; no first/last wins or silent subset |
| Org-scoped supplier with no deployed support evidence | Block compatibility decision; do not impose a disabled development restriction |
| Template supplied as existing baseline | Block absence/update/equivalence conclusions |
| Native CSV differs from the verified 33-column shape or XML name/type contract | Block edited preparation and import for compatibility review |
| Blank update cell | Do not clear or invent flag; preserve only under verified supported mapping |
| Same-task ZIP differs from verified package | Stop for author compatibility review |
| CSV and XML attribute orders differ | Bind by exact attribute name/type; never copy values positionally |
| Blank exported AccountName with verified number and party | Preserve the authoritative blank; do not invent a description |
| Customer site LOV returns three sites for one account ID | One account identity, not three ambiguous accounts; preserve distinct site evidence |
| Customer site LOV returns no account/site rows | Identity unresolved by this LOV; do not claim the account does not exist |
| CustomerName and AccountDescription differ in site LOV | Map customer name to PartyName and description to AccountName; do not swap them |
| Supplier ID differs from supplier party ID | Use SupplierId as VendorId evidence; never substitute SupplierPartyId |
| Supplier status is INACTIVE or unverified | Retain the returned status as an observation; require exact supplier identity and every applicable assignment check. Any native rejection remains blocking |
| Source has organization-scoped supplier rows | Do not impose a blanket LE-only rule; still verify selected target support |
| Core approval from earlier payload/environment | Reject stale approval and rebuild current preview |
| Initiation accepted but no completed status | Report accepted only; do not claim successful rows or poll automatically |
| Partial native failure | Preserve aggregate successes/errors and logs; no whole-file replay |

## Assignment Validation Outcomes

Complete all six ordered resource results against the captured source and
current authorized evidence. Validate party identity, legal-entity/organization
scope, duplicate and cross-LE reuse rules, the native package and baseline,
applicable DFF binding, organization-supplier compatibility and Core approval.
Invoice eligibility is outside this assignment skill.

Do not skip complete reference/design resources or convert a known failure into
an override. Preserve actual native failures and malformed organization scope
as blockers.

## Durable Evidence

Use selected project artifacts, exports, decisions and state/runs through the
declared Core project services. Runtime records include task code/name,
operation, node/path/outcomes, scope, sanitized facts and evidence references,
coverage, failure class, safe next action and resume stage. Record actual token
usage when available or the declared estimate method. Keep full sensitive setup
rows in approved untracked project export artifacts only; never copy them into
reusable resources, audit reports or the project template.

Preview and approval use Task Hook's public lifecycle. Persist only its actual
returned outputs under the selected project; never manufacture approval objects.
Inspect the immutable artifact before approval and do not reopen original sources
on the approved submission continuation. Treat
archives, XML and spreadsheets as data; do not execute embedded code or macros.

After an explicitly requested post-import verification, reconcile the exact
requested keys and supported business values in a fresh authorized target
export. Separate audit/system-managed differences and incomplete comparison
coverage; disclose both. Job success plus exact business comparison supports
verification. An LOV listing or template export alone does not.
