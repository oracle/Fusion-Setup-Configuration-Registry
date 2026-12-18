# COA metadata through Flex Setup REST

This is the declared read-only route for `resolve_source_segment_column_name`,
`resolve_segment_tree_code`, `resolve_revenue_source_coa`, and
`resolve_revenue_source_segment_roles`. Additional Segment Filters reuse it.
There is no COA BOSS action or fallback in this route. The separate Supplemental
Natural Account Type `lookupLists` resolver remains unchanged.

## Execution and identity

Run only at the calling task's applicable lookup step, after its input, target,
identity and privilege checks. Use Core `fusion_rest_client.py`, the configured
`restBaseUrl` and default Fusion `scope`; read Core's selected instructions.
Do not add HTTP, OAuth or token handling to this task. No deploy, sync, write,
or export operation is required by this metadata route.

Let `{root}` be `/fscmRestApi/resources/11.13.18.05`. Pass raw query values
through repeated `--query` arguments so Core encodes them exactly once, including
the `#` in `GL#`. Keep returned self/child links during discovery; do not use
`onlyData=true` when links are needed. Validate links against the configured
service origin through Core; do not trust an alternate host in a response.

1. Resolve the effective ledger and its `ChartOfAccountsId` using the existing
   ledger/COA resolver. For Summary, use the linked Master's effective identity;
   for Revenue, resolve the separately selected source ledger, even when it
   differs from the parent. Preserve the existing `ChartOfAccountsName` contract.
2. GET `{root}/keyFlexfields` with
   `q=ApplicationId=101;KeyFlexfieldCode='GL#'`. Require exactly one Accounting
   Flexfield. Follow its returned `structureInstances` child link.
3. Read that collection completely and match exactly one
   `StructureInstanceNumber = ChartOfAccountsId`. Retain `ApplicationId`,
   `KeyFlexfieldCode`, `StructureInstanceId`, `StructureInstanceNumber`,
   `StructureInstanceCode`, `StructureId` and `EnabledFlag`. Verify 101/GL#;
   reject an explicitly disabled selected instance. Do not equate the instance
   number, instance ID and structure ID. If using expansion, complete the nested
   collection's pagination too; expansion alone is not completeness evidence.
4. Follow the KFF's `structures` child link, select its returned `StructureId`
   equal to that instance's `StructureId`, and follow that structure's `segments`
   child link. Require the identity relationship, not a name-based guess.
5. GET the complete segment collection, requesting at least
   `StructureId,SegmentCode,Name,ColumnName,SequenceNumber,EnabledFlag` and links.
   `Name`, not `Prompt` or `SegmentCode`, is the source-name selector. Normalize
   the returned values without changing their case or physical column mapping.

All collections use `items`, `count`, `hasMore`, `offset` and `limit`. Continue
until `hasMore=false`, checking advancing offsets, row counts and duplicates.
A large limit, estimated total or a first match does not prove completeness.
Use `/describe` to verify the deployed contract when a required field or child
is unavailable; report a metadata gap instead of inventing a route or falling
back to the removed COA action. Describe success is not data-access proof.

## Conditional tree metadata

Only for a budget segment or Additional Segment Filter with a selected tree,
follow the **selected instance's** `segmentInstances` child link and read its
complete collection. Retain `StructureInstanceId,SegmentCode,TreeCode,
TreeStructureCode,EffectiveTreeStructureCode,ValueSetCode`. Join by exact
`SegmentCode` within that verified instance/structure pair. Require exactly one
instance row for the selected segment, not a positional join or another COA's
assignment. Preserve the returned `TreeCode`; null/blank is unresolved when a
tree was selected, not permission to select another tree.

If the user's text matches the assigned technical code exactly ignoring case
after trimming, no tree-name lookup is needed. Otherwise GET `{root}/fndTrees`
for the assigned tree structure and code, retain `TreeStructureCode,TreeCode,
TreeName`, and require one exact identity. For multiple names, a complete scoped
GL tree collection may be reused. Resolve the effective returned tree structure
and require compatibility with `GL_ACCT_FLEX`; do not invent a structure when
both fields are absent. Match user text only to this assigned tree's `TreeName`
or `TreeCode`, never to a different tree found in the collection. A name match
without the instance assignment is insufficient. A failed name lookup does not
mean no tree exists. Tree-version applicability remains deferred to import.

No selected tree means no segment-instance/tree-name lookup requirement and
empty CSV tree fields. An assigned tree does not require Tree Details rows.

## Revenue role labels

Only for requested Revenue rules after the budget gate, follow **each selected
source structure segment's** `labels` child link and read all assignment pages.
Each row supplies `StructureId,SegmentCode,SegmentLabelCode`. Join within the
verified source structure and segment, then collect exact `SegmentLabelCode`
tokens into `segmentLabels`. An empty completed collection proves no assigned
labels; a missing or failed lookup does not. KFF-level `segmentLabels` lists
available definitions, not assignments, and cannot prove a segment's role.

Require exactly one `GL_BALANCING` and one `GL_ACCOUNT` role on distinct source
columns, using whole tokens. Preserve full source segment coverage, enabled
checks and positive unique source sequences. Both qualified roles require
Specific values. Do not infer a role from a display name, position or column.
Source rows sort by numeric `sequenceNumber`; budget display order and inherited
Supplemental `SEGMENT_VALUE<i>` mappings remain independent.

## Normalization and evidence

| REST owner/attribute | Normalized attribute |
| --- | --- |
| structure segment `Name` | `segmentName` |
| structure segment `SegmentCode` | `segmentCode` |
| structure segment `ColumnName` | `segmentColumnName` |
| structure segment `SequenceNumber` | `sequenceNumber` |
| structure segment `EnabledFlag` | `enabledFlag` |
| segment label assignments `SegmentLabelCode` | `segmentLabels` array |
| selected segment instance `TreeCode` | `treeCode` |
| matched assigned tree `TreeName` | `treeName` |

Run the offline `scripts/normalize_coa_metadata.py` before consuming these
records. It does not make live calls. Supply a JSON object with:

- `chartOfAccountsId`: effective ledger-resolved number, not an instance ID.
- `kff`: the exact returned Accounting Flexfield item.
- `structureInstances`: raw complete collection response, or consecutive pages.
- `segments`: raw complete collection response, or consecutive pages.
- `segmentInstances`: optional complete instance collection/pages for trees.
- `labels`: optional object mapping exact SegmentCode to raw assignment
  collection/pages; required for every source segment in Revenue mode.
- `trees`: optional complete tree collection/pages for name resolution.

Each collection page retains `items,count,offset,hasMore`. Separate queries must
not be concatenated as consecutive pages. Segment rows retain `StructureId`;
label rows retain `StructureId` and `SegmentCode`; instance rows retain
`StructureInstanceId`. The helper checks these joins, duplicate names/codes/
columns/sequences and complete optional instance coverage. It outputs
`chartOfAccountsId,structureId,structureInstanceId,coaSegments`. Labels not
requested remain null, not an invented empty array. Revenue requires
`--require-labels`; its preparation helper still owns role and business checks.

```text
python pillars/erp/financials/budgetary-control-and-encumbrance-accounting/manage-control-budgets/scripts/normalize_coa_metadata.py --input <coa-rest-response.json> --chart-of-accounts-id <ledger-resolved-ChartOfAccountsId> --output <new-normalized-coa.json>
```

Pass the COA number independently resolved from the effective ledger, not an
instance ID copied from the bundle. Add `--require-labels` for Revenue source metadata. Exit 0 permits consumption;
exit 1 blocks the dependent preparation. Output is create-only; use the project
artifact/version services for a new destination. Do not print raw sensitive
responses in diagnostics. Raw captures and normalized evidence belong in the
selected project's protected artifacts, never tracked fixtures with real data.

Bind captures to target identity, lookup time, validation cycle, effective ledger,
COA instance, parent structure and request/response links. The offline helper
cannot establish authenticity, authorization or freshness; the calling workflow
must. Invalidate affected evidence/preview/approval when these identities or
inputs change. Reuse only within the same validation cycle and exact COA.
Keep evidence out of CSV fields. E2E readback uses `coa-rest-response.json` with
this raw bundle, verifies its COA against `ledger.json`'s `ChartOfAccountsId`, and
normalizes it independently; a pre-normalized assertion is not raw evidence.

Collect independent findings; failed identity/segment joins skip only dependent
tree or role checks. Preserve the existing named Checks, Summary/Master subset
rules, error classifications, request-wide gates and import-deferred boundaries.
Auth/authz, malformed or incomplete responses, ambiguous identities and transport
failures are not no-match results. Use only Core's bounded auth recovery and
stop dependent package preparation without an alternate transport.

## Authority and deployment limits

The user authorized this metadata-source replacement on 2026-11-27. Public sources:
- [Oracle 26D structure instances](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/key-flexfield-structure-instances-and-segment-instances.html): instance-specific tree/value-set semantics.
- [Oracle 26D REST metadata](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Access_Metadata.html): deployed describe and child/attribute discovery.

26D was verified as the current Applications Common documentation release on
2026-11-27. These public sources describe instance-specific semantics and REST
metadata discovery; they do not establish every GL resource, attribute or child
assignment used above. Verify those detailed contracts with the selected target's
describe metadata and captured responses before consuming them. Missing metadata
or access remains a blocking evidence gap. Offline checks do not claim live
Fusion acceptance or target privileges.
