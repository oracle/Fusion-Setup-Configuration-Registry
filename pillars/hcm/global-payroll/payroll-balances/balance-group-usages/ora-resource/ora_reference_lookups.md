# Balance Group Usages Reference Lookups

The TABLE create route always verifies the LDG and balance-group reference from the environment. Verify the exact supplied code without reinterpreting it as a name. Name-to-code resolution requires an explicitly supplied name and the user's explicit authorization for that mapping. All requests use the selected environment's restBaseUrl, core OAuth authentication, and REST-Framework-Version: 9. No data mutation endpoint is selected here. The Delete state-resolution route below may delegate setup-data export process creation to the existing exporter under its approval policy.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_target_environment_release | Before every Balance Group Usages task operation | Exact target environment and its configured restBaseUrl | GET /api/fusion-common/topologymanager/v1/environmentInfo through core.fusion-api.rest-api-client using fusion_rest_client.py --service fusion-common and core.auth.fusion-oauth-authentication with fusion_common_scope | releaseVersion | Require a successful response from the exact configured target with one current releaseVersion containing five dot-separated numeric components; do not infer eligibility from releaseName, lastShippedReleaseVersion, an environment name, or a repository catalog | Verified current target releaseVersion and target identity | Stop on missing, malformed, ambiguous, or failed retrieval; do not perform task-specific reads, metadata requests, sample generation, export, validation, preparation, preview, or import |
| find_legislative_data_group_by_exact_name | Create, Update, or Delete using an LDG name establishes ownership | LegislativeDataGroupName | GET /hcmRestApi/resources/latest/legislativeDataGroupsLOV using the exact-name request below | Name, LegislativeDataGroupId, LegislationCode, hasMore | Require complete paging and exactly one returned row whose Name exactly equals the supplied name | LegislativeDataGroupName: exact returned Name; LegislativeDataGroupId and LegislationCode: retained lookup evidence | Stop on zero or multiple exact matches, missing fields, incomplete paging, authorization, transport, or response-shape failure |
| resolve_balance_group_reference_in_ldg | Create or Update verifies an exact supplied code, or resolves an explicitly supplied name only after explicit authorization for that mapping | Exact supplied BalanceGroupCode, or explicitly authorized BalanceGroupName resolution, plus verified LDG ID and legislation code | GET /hcmRestApi/redwood/11.13.18.05/payrollGeneric/payrollGenericQuery using the direct resolution request below | BaseGroupName, GroupName, LegislativeDataGroupId, LegislationCode, BalanceGroupId, count, hasMore, limit, offset | Read complete pages in the verified scope, collapse identical stable IDs, and match the supplied code exactly against BaseGroupName. Only an explicitly authorized name-to-code request matches its supplied name against GroupName; apply scope precedence | BalanceGroupCode: unchanged exact supplied code, or separately recorded actual code from the explicitly authorized name resolution; retain original fields, stable group ID, scope, and mapping authorization | Stop on missing input, no match, ambiguous identities, conflicts, missing code/scope, incomplete paging, authorization, or transport failure; zero code matches never authorize name fallback |

## Legislative Data Group exact-name request

```text
<restBaseUrl>/hcmRestApi/resources/latest/legislativeDataGroupsLOV?limit=2000&onlyData=true&orderBy=Name&q=Name%20%3D%20%27<encoded-name>%27
```

Escape any single quote in the supplied name as two single quotes for the Fusion string literal, then percent-encode that substituted name once. Preserve the other parameters. Retain the exact supplied name for response matching.

## Direct balance-group reference resolution

Invoke this contract for every balance-group reference. Verify the LDG first, retaining its ID and legislation code. Use core/fusion-api/rest-api-client/scripts/fusion_rest_client.py with the finder as one complete --query value, REST-Framework-Version 9, and core OAuth authentication. Its standard percent-encoding is transport serialization, not a change to the finder structure.

```text
GET /hcmRestApi/redwood/11.13.18.05/payrollGeneric/payrollGenericQuery
finder=findByWord;PayRestName=BalanceGroupUI_BalanceGroupVO,AdditionalViewCriteria=SearchCriteria,DisplayAttributes=BaseGroupName||GroupName||LegislativeDataGroupId||LegislationCode||BalanceGroupId,ParameterKeys=pBalGroupName||pLegislativeDataGroupId||pLegislationCode,ParameterValues=||<verified-ldg-id>||<verified-legislation-code>
limit=500
offset=0
onlyData=true
```

Leave pBalGroupName empty to obtain the applicable collection for code verification. This criterion searches display names, so passing a code into pBalGroupName is not a valid code-existence check. Require a positive integer verified LDG ID and preserve the verified legislation code. Read every page until hasMore is false, advancing offset by the actual returned page count; stop if paging does not advance or response shape is invalid.

BaseGroupName is the actual base code (BASE_GROUP_NAME); GroupName is the separate translatable display name. Map BaseGroupName to the HDL BalanceGroupCode field. Never use the generic Code or Meaning fields as a balance-group code.

## Scope and identity rules

| Situation | What Happens |
|---|---|
| Row has an LDG ID | Accept only the exact verified LDG ID, with any populated legislation code equal to the verified legislation |
| Row has no LDG ID but has a legislation code | Accept only the verified legislation; treat it as legislation-wide, not as an LDG-specific record |
| Row has neither LDG ID nor legislation code | Treat it as global only when it is returned by this request bound to the verified LDG and legislation; retain that scoped-request evidence. Do not infer global applicability from the code prefix alone |
| Same BalanceGroupId repeats | Collapse only when BaseGroupName, GroupName, LDG ID, and legislation agree. Repeated identical rows for the same underlying group are not distinct candidates; conflicting identity values block resolution |
| BaseGroupName, GroupName, or BalanceGroupId is missing | Stop rather than assigning a code from a name or choosing an unidentifiable row |
| Applicable candidates span scope levels | Prefer exact LDG candidates, then matching legislation-wide candidates, then global candidates. Check uniqueness at the first scope with exact matches; never use a less specific scope to escape ambiguity |
| A supplied code candidate exists | Match it exactly against BaseGroupName across applicable records first, then apply scope precedence and require one distinct group ID |
| Complete code lookup has no exact code match | Report zero matches in the verified code source and stop. Do not reinterpret the code value as GroupName, replace it, or silently start name resolution |
| Direct lookup establishes complete unique code evidence | Use the unchanged supplied code, or the separately derived code from an explicitly authorized name resolution, without starting a setup export |
| Direct lookup cannot establish complete code evidence | Stop with its actual finding; do not silently substitute the old export-only restriction or create another export |

## Balance Group Code verification rules

| Situation | What Happens |
|---|---|
| Intake supplies BalanceGroupCode | Keep that exact field-value pair and verify it against the documented code column in the verified LDG; no name reinterpretation or punctuation/case normalization |
| Code lookup returns one exact match | Use that environment-confirmed code; no name conversion is needed |
| Complete code lookup returns zero exact matches | Stop and report the exact code finding; request a correction or explicit mapping. Do not search that value as a name |
| Code is absent or blank and a balance-group name is supplied | Keep the name in its supplied field. Request the required code or explicit authorization to resolve this named group to its actual code |
| Both an existing code and explicit name are supplied | Require both to identify the same record; stop on conflict |
| Both the code and balance-group name are absent or blank | Request a code or balance-group name; never reuse the usage name |
| Code lookup is incomplete, unavailable, or ambiguous | Stop before HDL preparation; do not fall back to a name or pass the candidate unchanged |
| A reference export already exists for this scope | It is not required for direct code resolution; do not poll or duplicate it as part of this route |
| A prepared preview includes BalanceGroupCode | Include only the unchanged verified supplied code, or the actual code from an explicitly authorized name resolution, with original fields and mapping provenance retained |
| Fusion subsequently rejects the code during HDL processing | Report the exact loader error through the authorized status workflow; do not silently replace the code or resubmit |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| A response reports hasMore | Continue with the same request and the next offset until hasMore is false; retain all exact matches before checking cardinality |
| A lookup returns no match, more than one match, inaccessible data, or an error | Stop and return the unresolved or ambiguous reference; do not select a result automatically |
| Create or Update requests MATRIX with complete mapped item values but no local dimension-code/position precheck | Do not invent an API or compare codes with display-name fields. Record unavailable optional checks as deferred to Fusion and continue after normal schema/action/type validation; do not ask for a waiver or require a new lookup contract first |
| Create or Update requests an existing ReportSortCode without environment evidence | Use a confirmed lookup if available; if only optional precheck mechanics are missing, preserve the supplied code and record target validation as deferred. A newly created sort remains a staged dependency requiring terminal successful loading of that exact source; missing sort identity/settings are unresolved inputs, and initiation or unrelated results do not satisfy the dependency |
| TABLE create has no matrix items or report sort | Verify the LDG and exact supplied balance-group code; name-to-code resolution requires explicit authorization and does not overwrite supplied fields |

## Key and Export Field Provenance

Preserve supplied field-value pairs during every lookup. Usage Code is a
same-field label for BalanceGroupUsageCode; GroupUsageName, BaseGroupUsageName,
and an exported display/name value must not be treated as that code without an
established source-to-key mapping. A similar spelling, underscore/space change,
case-normalized match, or name-only export cannot establish code identity,
absence, record format, or complete child scope. If the mapping is unknown,
report that limitation rather than declaring the requested code not found.

For example, a supplied EXAMPLE_USAGE_1 remains EXAMPLE_USAGE_1 in
BalanceGroupUsageCode. A returned name EXAMPLE USAGE 1 is a separate field and
does not authorize replacing that code or borrowing the named row's format or
children. A generic affirmative following an assistant-proposed interpretation
does not create missing server-side identity evidence.

### Explicit code and name association

Treat a usage code and usage name as distinct values, not competing spellings.
For example, a user may explicitly state that code EXAMPLE_USAGE_1 and name
Example Usage 1 identify the same usage in the selected LDG. Accept and retain
that scoped association; no separate approval or repeated clarification is
needed. Merely observing similar strings or receiving a generic affirmative
without that association is insufficient.

Use the exact supplied name and exact verified LDG to locate one current record
through the declared read/export route. Retain its actual exported base name,
parent linkage, FormatType, and complete child evidence separately from the
supplied code. Keep the supplied code unchanged in BalanceGroupUsageCode when
generating HDL; do not copy the name or base name into that field. Link children
through the selected export/read contract's parent relationship, not a guessed
code-to-name equivalence. Record the user's association and successful scoped
lookup in Task Hook evidence. No validation override is needed merely because
these different fields contain different text.

If the exact scoped name has no match, multiple matches, incomplete child
coverage, or server evidence contradicting the supplied association, report the
specific conflict. Ask only for that unresolved fact. Never declare a code
missing solely because an export name column does not contain it, and never
generalize one supplied association into an automatic underscore/space mapping.

### Additional match criteria and linked usage ID

Accept optional BalanceGroupCode and FormatType as exact disambiguation filters
for existing usage resolution. Keep them distinct from the metadata-defined HDL
user key. Do not discard supplied criteria or select the first row when several
usages share a group and format.

1. Resolve the supplied BalanceGroupCode with the documented code resolver in
   the verified LDG/legislation context. Retain the returned BalanceGroupId,
   BaseGroupName, GroupName, and group scope separately from usage scope.
2. To retrieve linked usage IDs, this workflow selects the existing
   [full Balance Group direct duplicate request](../../balance-groups/ora-resource/ora_reference_lookups.md#balance-group-direct-duplicate-resolution)
   as a read-only group/usage association lookup through the shared REST client.
   Use its exact confirmed finder and full DisplayAttributes list, including
   BalGrpUsageId and GroupUsageName. Supply the verified group display name as
   pBalGroupName, and the verified LDG ID and legislation as its other parameters.
   Do not substitute the code into a display-name parameter. Do not guess a usage
   VO, new finder parameter, or FormatType/usage-code attribute on this group VO.
   Stop on hasMore=true or incomplete response; this full contract declares no
   offset. Keep returned who fields out of durable evidence and reports.
3. Retain every distinct BalGrpUsageId and GroupUsageName before deduplication.
   Repeated BalanceGroupId values can represent different linked usages; never
   collapse them into one group row and lose the usage IDs. Deduplicate only
   identical group/usage associations. Select the exact confirmed group identity
   and exact supplied/explicitly associated usage name, requiring one nonblank
   usage ID. The reduced group-code lookup omits linked IDs and is insufficient
   for this step.
4. Correlate that association with a complete selected-environment usage export
   or confirmed usage read: require exact usage name, usage LDG, related balance
   group code, and supplied FormatType. FormatType and usage LDG come from this
   usage evidence; blank LDG/legislation on the joined global-group row describe
   the group, not the usage. A shared group never establishes its usages' LDGs.
   Report zero, multiple, or conflicting associations precisely.
5. Return the unique BalGrpUsageId with the separate evidence sources, original
   inputs, selected usage fields, and coverage. Preserve the supplied usage code;
   the joined lookup does not return its stored code and therefore cannot
   server-verify that code. After a row-not-found load failure, report the resolved
   ID as a supported alternative for a separately requested corrected attempt,
   not proof that the failed code key was valid. Before a later ID-based deletion,
   refresh the joined association and scoped usage evidence or obtain a direct
   ID/key-map read, then apply the normal supported-key and child-scope checks.

## Delete Evidence and Lookup Scope

The existing LDG resolver is applicable to Delete when an LDG name is used. The balance-group resolver and new dimension/sort creation lookups are not deletion prerequisites unless a selected target key actually uses those references.

For a supplied DELETE source, preserve its exact selected keys and validate the captured records through the normal loader session. A keyed source can identify explicitly listed records without a separate existing-usage discovery query. It cannot establish that it lists every existing child.

For a request such as "if MATRIX, first delete all items", establish the exact existing usage format and complete child set before generating child rows. Use automatic existing-state resolution below: evidence must come from a confirmed target-environment read contract, a current export produced through the routed workflow, or a current supplied export explicitly chosen by the user as authoritative for this environment, LDG, usage, and child scope. Require one exact usage identity, each child's parent identity, exact SourceType, Position, and BalanceDimensionCode, and evidence of complete paging/export coverage. Missing, inaccessible, incomplete, or ambiguous evidence blocks derivation.

### Automatic existing usage state resolution

`resolve_existing_usage_state` takes the selected environment, exact supplied
LegislativeDataGroupName, and exact BalanceGroupUsageCode, plus optional exact
BalanceGroupCode, FormatType, and explicitly supplied/associated usage name. For every prompt-driven parent usage deletion, including conditional MATRIX or all-child scope, run it automatically before preparing HDL. Do not ask the user to supply FormatType, discover children manually, or
provide an export merely because those derived values are absent at intake.

1. Confirm the LDG with `find_legislative_data_group_by_exact_name`. Preserve
   supplied identity values separately from resolved IDs and state.
2. Select a confirmed usage/item read contract from target metadata, maintained
   API documentation, or an existing scoped project contract. This workflow
   explicitly selects read-only contract discovery and the resulting GETs through
   `core.fusion-api.rest-api-client`, with core OAuth, the configured restBaseUrl,
   and REST-Framework-Version 9. Follow only documented or metadata-advertised
   resource/describe links. Do not guess a VO, finder, path, filter, or field from
   component names or reuse the balance-group lookup as a usage lookup. Loader
   component metadata alone is not proof of a business-data read endpoint.
3. If no confirmed direct read contract is available, route current-state
   retrieval to `shared.setup-export.task-level-export` for task
   ORA_PAY_MANAGE_BALANCE_GROUP_USAGES, offering Global Payroll, functional area
   Payroll Balances. Request populated setup data (`--data`), not the default
   template. This necessary task-scoped evidence export is included in the HDL
   preparation request: run it automatically without a separate approval prompt.
   Follow that skill's catalog, environment, access, output, and polling rules;
   do not ask the user to produce the export themselves. Use only confirmed
   export criteria and source-to-HDL mappings. A template or successful export
   status alone does not establish usage state or child coverage.
4. For either route, resolve one usage in the verified LDG: use the exact code
   through a proven code-column mapping, or the exact name through an explicit
   scoped code/name association as described above. A name/code text difference
   alone is not a lookup failure. Read the selected record's stored FormatType; do not
   infer it from its name, child count, creation sample, or prior load. Enumerate
   all children linked to this exact parent, retaining exact SourceType, Position,
   and BalanceDimensionCode. Complete pagination or verify export coverage,
   including child sections; an absent child section is not zero-child evidence.
5. Apply every supplied group/format criterion using the additional-match route
   above when needed, and retain its unique linked usage ID when available.
   Return the exact parent identity, FormatType, complete child identities,
   environment/source provenance, and coverage result. Feed these derived values
   to Delete validation. Do not overwrite supplied business identifiers.
   A successful lookup can satisfy existing-state evidence without asking the
   user to designate an export separately; an externally supplied export still
   requires the user's explicit authoritative-source selection.
6. Report not found only after a complete, correctly mapped exact-code lookup.
   Report ambiguity, authorization failure, transport failure, unavailable
   contract, or incomplete coverage as the actual lookup failure. If both the
   documented read route and permitted export route cannot establish state,
   report the attempted route and precise integration gap. Request user help
   only for the unresolved access, mapping, environment, or source choice;
   do not relabel an unavailable lookup as missing FormatType input.

When resolution establishes one valid target through confirmed identity mappings,
continue automatically through native HDL source generation and validation.
Do not add an approval gate between successful lookup and file generation.
Missing FormatType or child fields at intake are lookup work; a missing or
ambiguous identity after lookup is a validation issue that must be disclosed.

This is a state-resolution workflow, not a claim that a particular direct usage
endpoint has been verified. Record a discovered contract's source, field mapping,
parent-child relationship, filters, and paging semantics before using it. It
never authorizes REST DELETE or bypasses HDL metadata and approval checks.

### Delete HDL field values and execution mode

Return complete child values for the combined source, including SourceType, Position and BalanceDimensionCode. Validate the HDL representation of each field; an internal export code and a user-facing HDL value may differ. Reuse a confirmed target mapping or a proven exact prior HDL value in the same environment/reference context with fresh parent/child correlation. Retain raw values and mapping provenance separately. Do not relabel a name column as a code column, infer a translation, or omit supported requested nonkey fields to avoid resolving them.

The default output is one BalanceGroupUsage.dat with all verified child DELETE rows before the parent DELETE. Complete pre-delete scope is required; a prior child load and a post-child zero-child export are not default preparation prerequisites. Resolve FormatType automatically from the supplied LDG and usage identity even when the user does not mention MATRIX.

Only when separate loads are explicitly requested or a verified BGU-specific requirement selects that mode, re-establish complete current zero-child evidence after terminal child success and before releasing the separate parent stage. An old pre-delete export is insufficient for that separate-stage gate. Generic HDL instruction-order guidance alone does not select separate loads.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When | Resolver |
|---|---|---|---|---|---|---|---|---|
| BGU.LOOKUP_RELEASE | step | 1 | reference_lookup | resolved->BGU.CHECK_RELEASE;blocked->BGU.RELEASE_BLOCKED | none | stop | Every task operation; execute only find_target_environment_release, not task-specific balance, metadata, or reference lookups | find_target_environment_release |
| BGU.RESOLVE_REFERENCES | decision | 6 | reference_lookup | resolved->BGU.ENFORCE_DESIGN;blocked->BGU.HANDLE_ERROR | BGU.RESOLVE_DEPENDENCIES | stop | Create or Update verifies LDG and balance-group references; prompt-driven parent usage Delete automatically resolves format and complete child scope for one combined source without create-only lookups | find_legislative_data_group_by_exact_name; resolve_existing_usage_state |

## Sources

- User-confirmed V2 diagnostic outcome: creating a new report sort with identical SortName and ReportSortCode, then using that exact key in the BGU after the sort load succeeded, resolved the earlier reference failure in the current environment. This evidence does not establish a universal Oracle name/code equality requirement for existing sorts.

- Live target discovery confirmed the direct query returns BaseGroupName, GroupName, LegislativeDataGroupId, LegislationCode, and BalanceGroupId with complete paging, including identical repeated rows of one global group.
- Oracle PAY_BALANCE_GROUPS_VL: https://docs.oracle.com/en/cloud/saas/human-resources/oedmh/paybalancegroupsvl-7301.html (BASE_GROUP_NAME and GROUP_NAME are distinct columns).

- Current user instruction: preserve supplied field-value pairs exactly. Do not reassign a code to a name field, change identifier punctuation or case, or copy a value into another business field without explicit user authorization. This supersedes earlier automatic name fallback and single-value sort copying; prior diagnostic outcomes are evidence, not mapping authorization.
- Developer-provided BalanceGroupUsage-HDL.md.
- ../balance-groups/ora-resource/ora_reference_lookups.md: Legislative Data Group exact-name resolution and BalanceGroupUI_BalanceGroupVO SearchCriteria finder structure.
- Target live HDL metadata: BalanceGroupCode identifies the balance group within an LDG; GroupName is the translatable name and is a separate field.

- User-requested standard HDL Delete support, including explicit child-first removal for MATRIX usages.
- Oracle, The DELETE Instruction: https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/the-delete-instruction.html (DELETE syntax, component support from View Business Objects, and unpredictable instruction processing order).
- Oracle, Example of Loading Payroll Balance Group Usages: https://docs.oracle.com/en/cloud/saas/human-resources/fapus/example-of-loading-payroll-balance-group-usages.html (component and field names; this MERGE example alone does not prove DELETE support or deletion keys).

## Minimum Release Lookup Source

- Developer instruction: all Payroll Balances tasks require 11.13.27.01.0 or later.
- Release-discovery contract: shared/baseline-assessment/topology-manager/environment-info/references/evironment_info.md. Use the declared core REST client directly for this preflight, without invoking the separately release-gated environment-info skill.
