# Read a lookup code's creator

Use this read-only workflow for an explicit inquiry about a lookup code's creator.
It reuses [Core Apps Common Lookups](../../../../../../core/fusion-api/apps-common/lookups/SKILL.md)
and its REST client. It requires no mutation approval and never authorizes a code
update; code updates are unsupported by this Payables skill.

## Retrieve through Core

1. Resolve the selected environment and exact parent using the task's
   [identity workflow](generic-lookups.md#identity-discovery). Keep owning
   ApplicationId separate from ViewApplicationId; do not assume view 200.
2. Follow that parent's actual returned lookupCodes collection link. Check the
   link against the selected trusted environment before sending credentials.
   Use its relative path, never construct opaque parent or child identifiers.
3. GET the collection through Core. Keep LookupCode, ViewApplicationId,
   CreatedBy, Tag, links and paging metadata. A fields projection must not omit
   those fields. Read all advancing pages, then match the exact LookupCode and
   ViewApplicationId under that parent. Do not use an enabled-only/date filter.
   An optional exact-code filter requires service-supported literal escaping;
   a full collection read avoids guessing query syntax for unusual codes.
4. Require exactly one matching code. Its own CreatedBy is the answer; not
   the parent CreatedBy, LastUpdatedBy or a translations row's CreatedBy.
   A known child item link can be read again through Core for current values.
   Do not manufacture an item link after an empty collection result.
5. Preserve environment, parent-link association, observation time and response
   provenance separately. Return the exact code-level creator and the audit result;
   a receipt does not independently prove current live state or authorize a write.

```bash
python3 pillars/erp/financials/payables/scripts/guarded_rest.py \
  --task-code AP_MANAGE_PAYABLES_LOOKUPS --expected-username '<resolved-account>' \
  '<returned-relative-lookupCodes-collection-path>' \
  --query 'limit=100' --query 'offset=0'
```

Apply the [authenticated-account contract](../../references/authenticated-actor.md).
Handle returned pages in memory, redact protected values and persist necessary
saved-response evidence through the task's declared project artifact services
with selected-project path checks. The native REST `--output` option and shell
redirection are not alternate persistence routes. Local receipt helpers below
still consume explicitly selected evidence files and create new output files.

Advance offset by the returned count until hasMore is false; retain each page
in request order. Never treat HTTP 200 with no items as a nonseed code. If the
code or its audit field is not exposed, report the limitation and creator unknown.
Do not switch to another lookup category or authentication
identity. Use the normal auth/error route for 401/403. This workflow does not
introduce direct database access or claim REST can retrieve every UI-visible row.

## Validate saved responses

Save the resolved parent's exact identity in a protected temporary JSON file:

```json
{"LookupType":"SYNTHETIC_AP_TYPE","ViewApplicationId":200}
```

The example is synthetic, not a view default. Then extract the code audit data:

```bash
python3 pillars/erp/financials/payables/manage-payables-lookups/scripts/lookup_code_audit.py \
  --lookup-type SYNTHETIC_AP_TYPE --view-application-id 200 --lookup-code TEST_CODE \
  --parent-context '<protected-temporary-parent-key.json>' \
  --response-page '<protected-temporary-code-page-0.json>' \
  --output '<new-protected-code-audit.json>'
```

Repeat response-page for every actual page. The helper makes no HTTP calls.
RESOLVED returns targetKey, exact CreatedBy and isSeedData. Here isSeedData means
only equality to SEED_DATA_FROM_APPLICATION, not a universal classification of
all Oracle-seeded rows. It preserves case and whitespace; a missing,
null, blank, malformed or overlength creator is unresolved, not false.
The helper rejects wrong parent bindings, duplicate matches and incomplete paging.
CODE_NOT_VISIBLE means no exact code was exposed, not verified absence.
Exit 0 means saved evidence resolved; exit 1 means unresolved or persistence failed.
Outputs are exclusively created; existing files are not overwritten.

Keep raw responses and creator-bearing receipts protected and untracked; do not
copy personal audit values into reusable examples or public diagnostics. The
helper records input hashes but always states live_execution_verified=false.
Hashes and a caller-supplied parent key do not independently prove origin,
freshness, privileges or endpoint association. The invoking workflow owns those
checks. Never add CreatedBy or isSeedData to a POST/PATCH body.

## Audit field contract

Code-level CreatedBy is a read-only string with maximum length 64. Use the
returned lookupCodes collection link and its paging metadata; check the selected
environment's service description before execution. A schema guarantee does not
prove that a particular row is visible.
