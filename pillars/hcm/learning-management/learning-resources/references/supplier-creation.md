# Packaged supplier creation

Use `scripts/supplier_creation.py` from the repository root for new suppliers.
It reuses Core authentication, source validation, Task Hook and the live
approval protocol. No approval or authentication object is serialized.
Existing supplier updates retain their separate maintenance workflow.

## Initialize and retain intake

Choose an existing project's active Run Book and a new directory below an
explicit private runtime root **outside the repository and project**. The
coordinator derives the exact task context, task sequence and Run Book from
that project; it refuses mismatched environment properties or target origins.

```text
python scripts/supplier_creation.py --directory <private-root>/<new-run> initialize \
  --project <repository>/project/<project-id> --properties <properties-file> \
  --environment <selected-environment> --target <verified-fusion-origin> \
  --private-runtime-root <private-root> --request <request.json>
```

In these examples, `scripts/` means
`pillars/hcm/learning-management/learning-resources/scripts/`.
Request input uses the existing draft/normalized business keys:

```json
{
  "resourceType": "supplier",
  "operation": "create",
  "optionalOffer": "declined",
  "sharedDffOffer": "declined",
  "rows": [{"id": "supplier-1", "values": {"supplierName": "Example supplier"}, "materials": []}]
}
```

Empty provisional `values` are permitted before intake. Never invent a name.
`values` may contain `supplierName`, `description`, `contact`, and only the
Set/custom-field keys discovered for this configuration. Optional-offer state
must reflect the actual user answer; do not initialize a decline on their behalf.
Preserve row `materials` outside loader values. Accepted shared-DFF setup routes
to its separate provider/approval before resource creation can continue.

## Read-only stages

Run each command with `--directory <private-root>/<run>` before its stage name:

1. `collect-prerequisites`: verify current identity/access and tenant Set,
   Redwood and DFF configuration. Display the verified principal, both required
   privileges, supplying role, and configuration notices. Only missing, unselected
   contact visibility may remain pending in the early gate.
2. `generate-template`: generate the validated friendly XLSX with all supported
   applicable columns. Present the returned link and field classifications;
   preserve inline answers without requesting re-entry.
3. `record-template-delivery --message-ref <actual-message-or-link-reference>`:
   record actual presentation of the exact workbook. A fabricated receipt is
   never permitted.
4. `search-contact --row-id <id> --query <text> [--offset <returned-next-offset>]`:
   show accessible results, never automatically select the first. Next-page
   navigation retains the displayed query. Zero results permit correction or
   optional removal, never an assertion that the person does not exist.
5. `select-contact --row-id <id> --person-id <displayed-person-id>`:
   record an explicit user selection and verify its exact person ID/number.
   When the row already contains that exact user-supplied PersonId, this command
   uses exact lookup without requiring a fuzzy search. Names, email addresses
   and person numbers retain the displayed-choice workflow.
6. `prepare`: complete all duplicate pages, exact row/contact checks and full
   prerequisite gates; generate a one-load technical workbook internally.

Use `update-request --request <revised.json>` to retain new/changed answers or
`update-request --input <completed-friendly.xlsx>` after template delivery.
Workbook imports preserve materials and row identities; changed row counts need
an explicit complete JSON draft. A changed request invalidates derived selections,
checks, template delivery and source; regenerate/re-present rather than relabeling
old evidence. Expired evidence requires `collect-prerequisites`. A new epoch
requires a current template presentation before preparation.

When same-name suppliers exist, show identifiers/statuses and retain a row
`duplicateDecision`: either `{"action":"create-another","existingIds":["<each-current-id>"]}`
or `{"action":"use-existing","id":"<selected-id>"}`. Reuse never updates an
existing supplier; differing requested contact/description routes to maintenance.
All-reused requests finish without a load.

Required fields without a verified loader mapping block. Supplied child/DFF
values lacking a verified parent-link mapping remain retained and blocked;
never turn a REST attribute or optional template column into assumed loader
support. Do not supply a Set when filtering is disabled or default one when
enabled. Related Materials remain pending for their separately approved route.

## Approval, completion and recovery

`start-load-session` runs the unchanged Core JSON-line protocol on the current
stdin/stdout connection. Evaluate the returned rule resources against captured
records, send ordered `rules`, then `preview`. Present Core's validation report
and ask its exact approval question. Send `approve` with the current preview ID
only after the user's contextual approval. No saved receipt restores authority.

After accepted initiation, the coordinator automatically performs the separate
read-only status/error workflow every 15 seconds, bounded to 30 minutes, then
verifies a unique new supplier and all approved source values. Submission is not
completion. Preserve Core's initiation and status reports. `reconcile --timeout
<seconds>` resumes the same known request after an interrupted monitor; it never
uploads or initiates a second load. Readback ambiguity remains unresolved.
Honor an explicit submit-only request with `start-load-session --submit-only`;
later `reconcile` still monitors the same accepted request without resubmission.

A lost session before any write can start a fresh validation/approval session.
Every write journals intent first. A partial/uncertain submission blocks new
submission; reconcile a known Request ID or confirmed UCM upload. With neither,
report the unknown outcome and request external reconciliation. Never retry a write
automatically. Material failures and pending material operations remain separate
from parent creation results.

Business workbooks/evidence/checkpoints stay private. Project records contain
only sanitized operational stage/routing information and estimated token usage.
The coordinator does not require the historical runtime folders, helper scripts,
hardcoded supplier/person IDs, or pickle files.
