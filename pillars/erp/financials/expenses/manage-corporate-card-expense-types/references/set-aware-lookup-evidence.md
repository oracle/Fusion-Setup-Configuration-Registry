# Set-aware corporate card lookup evidence

The unexpanded generic lookup-code response does not expose reference-set
identity. This does not mean the supported read route cannot establish it.
The current generic lookup service description advertises `lookupsDFF` as an
exact one-to-one identity child, joined on ViewApplicationId, LookupType, SetId
and LookupCode. Read those coordinates only as identity evidence; do not edit
the child or interpret its configurable DFF fields as requested business inputs.

Oracle's [26D generic lookup GET response schema](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-genericlookups-genericlookups_id-get.html)
includes the expanded child and its SetId. The exact relationship must also be
verified from the selected environment's live `genericLookups/describe`; public
documentation or a historical export alone does not establish its current shape.

## Declared read sequence

Use the task capture command after binding the active project, exact environment,
catalog-supported task and privileges. Run its dry-run first, then run the same
command without `--dry-run` to perform the declared GET sequence below:

```text
python scripts/capture_lookup_evidence.py
  --project project/<active-project> --environment <selected-environment>
  --base-url <configured-https-origin> --set-code <implementor-set-code>
  --output project/<active-project>/exports/<new-capture-directory> --dry-run
```

It delegates HTTP/authentication to the existing core REST client, validates
the configured environment/origin, requests all pages of the fixed parent,
reference sets and returned code child, and expands `lookupsDFF` on every code
page. Offsets advance by the actual returned count, even if the server clamps
the requested limit. It stops only at explicit `hasMore=false`; malformed,
non-advancing, foreign-origin or ambiguous responses block. Capture is bounded
to 300 seconds and 50 pages per collection. Each request has at most 60 seconds.
It writes `lookup-evidence.json` only after the complete identity assembler
passes, and always retains `capture-audit.json` after acquisition begins.
Failed output directories are diagnostics, not reusable capture destinations.
Pass the successful `lookup-evidence.json` to normal workbook preflight below.

Do not stop merely because the first page has more rows: continue this declared
read sequence. Do not use parent `expand=lookupCodes` as a substitute; that
response may contain partial codes and lacks the qualified identity expansion.
The capture never builds a candidate or imports data.

For lookup-type Meaning/Description work, add `--bind-parent-view`. After the
initial exact parent read this performs a separate GET with
`finder=LookupTypeFinder;LookupType=EXM_CARD_EXPENSE_TYPE,ViewApplicationId=<actual-returned-view>`.
Require the same fixed parent state and returned URI; retain view-parents pages
and the view_binding with the source hashes. No view ID or item key is guessed.
Label-only captures may omit --set-code; the full code population still resolves
all observed SetIds for preservation, but no arbitrary selected set is invented.
Code rows continue to require their exact set evidence. Public 26D documents
this ViewApplicationId finder; do not invent an ApplicationCode parameter from
older generic-lookup prose. A failed explicit view lookup stops the route.

After the active project, target environment, exact task, privileges and source
paths are bound, select `core.fusion-api.apps-common.lookups` (Generic) and
`core.fusion-api.rest-api-client`. The capture uses the selected checkout's
public Core authentication and REST providers in process, with GET,
`REST-Framework-Version: 9`, the managed `auto` token cache and at most a
60-second HTTP request timeout. It binds one in-memory profile for URL
authorization, token acquisition, pagination and the single permitted 401/403
authentication refresh. It checks the profile before and after authentication
and HTTP, and stops on any change before publishing a response. It never
launches a subprocess that rereads mutable default properties, writes a
credential-bearing profile snapshot, or opens a browser for authentication.
Keep raw responses under the active project's `exports/`, with acquisition start
time and invocation/result provenance. No direct HTTP client or browser fallback
is selected. Bound a capture to 300 seconds and follow the owning read/auth retry
policy; never retry or initiate a mutation through this recipe.

1. GET `/fscmRestApi/resources/11.13.18.05/genericLookups/describe`.
2. GET `/fscmRestApi/resources/11.13.18.05/genericLookups` with exact
   `q=LookupType='EXM_CARD_EXPENSE_TYPE'`. Require one parent and use its actual
   returned ViewApplicationId, ModuleId, CustomizationLevel and lookupCodes link.
   Support either `links` or `@context.links`; require HTTPS and the configured
   origin. Never construct or decode opaque resource keys.
3. Independently resolve every supplied SetCode through `setIdSets` and its
   documented SetCodeFinder, or read the complete reference-set collection when
   multiple observed sets require mapping. Retain literal SetCode/SetId pairs;
   duplicate codes or IDs are ambiguous. A filtered response is not a complete
   reference-set catalog. Resolve additional observed SetIds before assembly.
4. GET the returned lookupCodes child link with `expand=lookupsDFF`, `limit=500`
   and `offset=0`. Paginate with advancing offsets until hasMore=false, retaining
   every page. Do not use the unexpanded response for final classification.
5. Require the described relationship's cardinality `1 to 1` and exact source
   and destination coordinates `ViewApplicationId, LookupType, SetId, LookupCode`.
   For every returned code require exactly one identity child. Accept a literal
   singleton array or a complete singleton collection; reject missing, multiple
   or incomplete children. Match child type/code/view to the parent code before
   joining its returned SetId to independently retrieved SetCode. Preserve all
   base-code business fields and exclude configurable DFF fields from intake.
6. Run the local evidence assembler, then the normal workbook preflight:

```text
python scripts/assemble_lookup_evidence.py
  --describe <describe.json> --parents <parent-page.json>
  --sets <reference-sets-page.json> --codes <expanded-code-page.json>
  --set-code <implementor-set-code> --environment <selected-environment>
  --base-url <configured-https-origin> --captured-at <actual-acquisition-start>
  --output <new-project-evidence.json>

python scripts/workbook_intake.py <input.xlsx>
  --lookup-evidence <new-project-evidence.json> --environment <selected-environment>
  --output <new-project-preflight.json>
```

Repeat `--parents`, `--sets` or `--codes` for ordered pages of the same collection;
repeat `--set-code` for the distinct requested sets. The assembler is offline,
refuses output overwrite and records raw-source hashes. Evidence must be no more
than 60 minutes old. Its exact output fits the workbook's existing lookup-evidence
contract; it does not authorize candidate construction or import.

The assembler requires each selected set/view association to be observed in an
existing returned full-key identity. If no such association exists, obtain a
separate source-qualified compatibility proof or stop; do not assume COMMON,
SetId zero, view zero, or generic compatibility in a fresh environment.

The full key permits the same LookupCode in different sets. Reject duplicate
complete keys, unknown SetIds, foreign-origin links, inconsistent parent/child
coordinates and incomplete pagination. Only this complete set-aware population
may establish a missing code in a requested set. An unavailable child or an
empty FSM export cannot establish absence. Standard task validation, immutable
artifact preview, approval, import and post-import reconciliation remain in force.
