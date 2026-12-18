# Fusion-generated SPL numbering

## Business default and compatibility

Preserve an explicitly supplied learning item number. Otherwise show **Generated
by Fusion**, omit the number from business values and initialize the request with
`self_paced_create_linkage.initialize`. Never generate a title/date/UUID-derived business number unless the user explicitly requests local generation. An internal import key is never a learning item number. The stored `SelfPacedImportKey` is internal linkage only.
Initialization survives interruptions and refuses conflicting claims.

Explicit numbers retain registration contract v5 and qualification v3. Generated
numbers use contract v7, qualification v5 and
`create_linkage=import_key_fusion_generated`. Both parent and content omit
`learningItemNumber`; neither a literal null nor display text is a submitted
value. Retain the complete live metadata for validation. In populated workbook/DAT
sections, serialize only the supplied fields in live-template order; omit unused
columns, including the business number. Parent and content share the stored key.
Uploaded files additionally link content/binary rows with
`SelfPacedContentImportKey`; generated content IDs remain omitted.

Pass the fresh v7 contract as `registration_contract` to
`self_paced_workbook.prepare`; this preserves template ordering while omitting unused columns from populated
sections. Core captures and serializes the resulting workbook or DAT.

## Qualification and guarded discovery

The accepted recovery method is **guarded discovery**, not a loader-returned
identity. An identical external concurrent creation remains a residual attribution
risk. Creation time only supports other evidence. Preserve existing items.

Use `self_paced_generated_identity` with the existing Core `FoundationReads`
client, after current identity/read access checks. It queries exact
`learningItemTitleFromDB` through `learningSelfPacedItems`. This field is a
**target-qualified capability absent from public Describe**, not a documented
public query field. Do not replace it with the unreliable public-title query.
Reject quotes, backslashes and control characters until an escaping contract is
qualified; never rewrite a title silently. Core owns URL encoding and transport.

For ordinary creates, collect the current deployed registration and REST Describe
through `self_paced_registration_audit.observe_deployed`. Leave the business number
empty and let Fusion generate it. The published import keys correlate parent,
content and attachment rows. Source-code review, an exact deployment/source build
match and a prior successful numberless load are not prerequisites.

The current metadata contract still validates section hierarchy, action support,
key mappings, payload exclusions and all other required fields. Preserve observed
mandatory flags in the metadata fingerprint; the parent number is server generated
even when marked mandatory. Core validates the exact prepared load before approval.
Legacy attributed source reviews remain readable as historical evidence; do not
fabricate or refresh source findings to authorize an ordinary create.

`catalog_foundations.collect` collects query qualification using at least two
known existing `generated_identity_controls` numbers. If none are supplied or
retained, `discover_controls` checks current Describe for collection GET and the
number/ID/title fields, then reads at most two 100-row pages from
`learningSelfPacedItems`, requesting only those fields. It selects two distinct,
query-safe existing identities other than the proposed title. This bounded
collection read is for controls only: it never proves title absence or selects
the newly created item. Malformed pagination, duplicate identities, insufficient
controls or failed reads prevent the automatic-number path; invalid explicitly
supplied controls are never silently replaced. No tenant numbers are built into
the skill. Insufficient discovered controls produce `SPL-NUMBERING-CHOICE`,
including for an empty catalog. Ask for an exact business number or retain the
automatic choice and pause. Never invent numbers, create control items or weaken
recovery checks. After explicit user selection, revise the retained proposal's
Number field, regenerate its request/linkage and collect current explicit-number
checks before the one final Core load approval. Preserve all other business answers.

Every selected control still requires independent number/ID reads, positive exact-title queries and a fresh random negative control. All
pages must complete; a rejected query, truncated page, wrong title, duplicate
identity or failed control blocks execution. The ordinary 15-minute evidence
window applies. A cached empty result is never enough.

## Submission and recovery

1. Collect a complete zero-match exact-title baseline before Core preview.
2. For multiple requested items, use [batch creation](batch-creation.md): one
   approved import contains all parents and their independently keyed content.
   Retain Fusion-generated numbers and qualify/recover each item separately.
3. Retain Core's immutable capture integrity and the SHA-256 fingerprint of its
   captured event. This is a **captured-artifact fingerprint**, not a fabricated
   ZIP hash: Core creates the final archive after approval. Save any independent
   input artifact hash separately. Never persist captured values or preview IDs.
4. The attached host claims the title atomically within the project and checks
   that this title and attempt have not already been reserved. Its same-title
   claim survives interruption. Independent titles may proceed before this item verifies.
   Immediately before sending approval, recheck the full registration
   and repeat the zero-match title read through Core. A collision or incomplete
   query stops submission; do not rename or invent a number.
5. Retain the accepted receipt separately from discovery. Require matching
   receipt/data-set identifiers, complete successful phases/counts, one loaded
   object, two loaded lines for URL/Assessment or three for uploaded-file creation, and no
   errors, held or unprocessed rows before discovery.
6. Require exactly one post-load candidate. Independently retrieve by number and
   ID, then read parent and its returned child links. Verify approved fields,
   lifecycle state, CAP, content type/options, URL or file identity and association. New default creates require Active/N/Y and usable content; explicit Draft requests require Draft/Y/N. Retained requests without publication intent keep their originally approved lifecycle rules.
7. Record the baseline, registration/capture fingerprints, receipt, query pages,
   recovered number/ID and verification findings with `guarded_discovery` and
   `loader_returned_identity=false`. Missing/multiple/mismatched results remain
   unresolved; resume bounded reads on the same receipt, never repeat creation.

On a later readback, refresh identity/access, the deployed registration and
query controls. Store the refreshed contract in
`foundations.generated_identity_registration` and controls in
`foundations.generated_identity_qualification`; its full registration fingerprint
must equal the submitted contract. Preserve the original facts and zero-match
baseline. Do not rerun the create-baseline step against an already created item.

`self_paced_session_runner.settle_generated_title` settles this title claim
only after full independent verification of its retained submission. Other
independent titles need not wait for this settlement. A title
claim with no receipt still requires proof of zero attempts before operator
reconciliation; do not automatically delete it or replay after a lost process.

If a downloaded template contains an unregistered, unused root attribute, retain
that discrepancy in metadata evidence and omit the column. A requested unmapped
attribute still blocks preparation; never silently drop supplied business values.
