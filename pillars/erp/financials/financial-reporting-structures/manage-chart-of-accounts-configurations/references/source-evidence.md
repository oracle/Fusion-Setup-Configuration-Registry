# Source evidence and release boundaries

Assignment research reviewed 2026-11-17; policy-creation extension reviewed
2026-11-26. The developer supplied an FSM export for
`ORA_MANAGE_COA_CONFIG` and a Rule Assignments template, then requested the
compact assignment workbook used to author this skill. The database extract
was explicitly excluded. Only schema and generic behavior are retained here;
tenant records, authentication configuration and private identifiers are absent.

## Current assignment-role validation scope

The developer subsequently requested that assignment roles be validated only
against REST. This instruction supersedes the workbook's policy-derived role
and user-role membership gates. The active rules resolve the supplied RoleName
(or explicit RoleCommonName) to one exact active rolesLOV identity and write
its RoleCode to the assignment CSV. Policy existence and dates remain separate
checks. Policy CSV roles are neither copied nor compared, and user-role
membership is not queried. The original source observations below remain
research evidence, not additional runtime role-validation requirements.

This reduced validation scope does not change Fusion's import behavior or
establish that every proposed combination will import successfully. Completion
still requires the existing load-result and post-import verification steps.

## Supplied contract

- The FSM assignment CSV supplies the exact 13-column header. Its sample has no
  assignment data rows; it is not a successful import example.
- The policies CSV supplies PolicyName, ValueSetCode, RoleCommonName and policy
  dates. It is the named local authority for policy selection at runtime after
  obtaining a fresh target export.
- The template supplies user-facing labels and the static maps. The developer
  explicitly requested no live lookup for those static maps, a mandatory
  strictly-future Start Date, and optional End Date.
- The workbook's proposed finite-policy EndDate default is adopted explicitly:
  when omitted, use the policy end date and disclose it. This is an FSCR default,
  not a claim that Oracle automatically defaults that value.

## Source-code contracts

Reviewed in `FUSIONAPPS_11.13.26.10.0_LINUX.X64`:

| Source | Evidence |
|---|---|
| `SVSPoliciesDistinctVO.xml` | Lines 32–34: policy role common name resolves display role through PER_ROLES_DN_VL; the seeded all-data role has an ASE_ROLE_VL exception |
| `SVSPolicyAssignmentsVO.xml` | Lines 61–80: exported user/context natural keys |
| `SegmentValueSecurityServiceAMImpl.java` | Lines 520–727: required carriers, name resolution and skipped unresolved rows; lines 904–1140: context names and all-values meaning |
| `UserPolicyAsgnmntsEO.xml` | Lines 570–590: AltKey excludes QualifierCode and EndDate |
| `UserPolicyAsgnmntsEOImpl.java` | Lines 1018–1051: overlapping-grant checks; lines 1133–1147: service path skips some UI validation |

## Public Oracle references

26D was the latest public Financials documentation checked, reconfirmed on
2026-11-30 from the unversioned Oracle Financials documentation landing page. When an exact topic
could not be retrieved in 26D, the accessible earlier release is identified.
These older pages are evidence, not a claim of target-release certification.

| Topic | Source and coverage |
|---|---|
| Current SVS setup | [26D configuration steps](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/key-steps-for-configuring-chart-of-accounts-segment-value-security.html) |
| Assignment dates, roles and compatible contexts | [26B spreadsheet guide](https://docs.oracle.com/en/cloud/saas/financials/26b/facsf/using-the-manage-segment-value-security-rules-spreadsheet.html); exact 26D page was unavailable during review |
| Role display/code mapping | [Current HCM rolesLOV guide](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-roleslov-get.html); RoleCode is the LDAP common name |
| Data access set | [26D dataAccessSetsLOV](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-dataaccesssetslov-get.html) |
| Asset book | [26D fixedAssetBooksLOV](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-fixedassetbookslov-get.html) |
| Business unit | [26C finBusinessUnitsLOV](https://docs.oracle.com/en/cloud/saas/financials/26c/farfa/op-finbusinessunitslov-get.html); exact 26D page was unavailable |
| Intercompany organization | [26A intercompanyOrganizationsLOV](https://docs.oracle.com/en/cloud/saas/financials/26a/farfa/op-intercompanyorganizationslov-get.html); exact 26C/26D pages were unavailable |

## Read-only evidence and limits

The developer-authorized PKCE probes returned HTTP 200 for rolesLOV,
userAccounts, userAccountRoles, and dataAccessSetsLOV. A display-role query
returned an inactive legacy and an active current role; an exact policy-style
code query returned one active role. User membership and the named data access
set were also found. The resource definitions retain these query shapes without
the tenant-specific sample values.

Business-unit, asset-book and intercompany lookups are documentation-backed and
were not live-tested. The special seeded all-data role's rolesLOV coverage was
not verified; unresolved special-role display mapping must block rather than
fall back to a guessed role. No import was performed during that initial read-only research. Later direct
policy imports are recorded below. The supplied export was
release 27.04, while source inspection was 26.10; runtime must confirm the
target export's shape and metadata before preparing an import.

## Policy-creation research, 2026-11-26

The developer expanded scope to creating new policies from the **Rules** sheet
in SegValSecurityTemplate.xlsx and authorized direct new-row FSM experiments,
REST research and SELECT-only database queries. This supersedes the earlier
exclusion of database research for the extension, while assignment roles remain
independent REST validation. Reusable contracts retain no tenant records.

The input sheet supplies policy name/description, role name, operator, From/To,
tree/version and policy dates, with Value Set and optional CoA/Segment header
context. Its Changed/Status/Key controls are not import inputs. Its embedded
LOV supplies the nine exact operator codes, including Oracle's DESCENDENT spelling.

### Import and grant processing source

The following source is **26.10**; live export/import evidence is **27.04**.
Agreement in this research does not remove runtime target-schema checks.

| Source | Observed behavior |
|---|---|
| `SegmentValueSecurityServiceAMImpl.java` | Lines 334–489: required policy carriers, value-set/tree/version resolution, derived PolicyCode and skipped unresolved rows; migration commits the definition |
| `SVSPoliciesEOImpl.java` | Lines 1233–1289: service insert updates an already-referenced grant when present; lines 1460–1467: service-path validation guard differs from spreadsheet flow |
| `SVSPoliciesEO.xml` | Lines 684–712: condition AltKey; lines 797–898: several operand/tree/multirow validations use that guard. CSV acceptance does not prove those validations ran |
| `TreeCodeVO.xml` | Lines 35–37: tree data-source parameters associate a tree with ValueSetCode; the declared SQL contract also scopes structure and exact version |
| `FunSyncFNDVO.xml` | Lines 22–33: selects pending policies with null status for grant synchronization |
| `MaintenanceStream.java` | SVS_HOUSEKEEPING / CSSVSFunSyncFND path calls SegValSecurityAM.createGrants and commits. This establishes a background completion path, not its deployment schedule |

An earlier direct-import policy, initially observed with blank status/grant,
was later exported with SUCCESS and a grant; the last updater was an ESS service
account. Requiring a Windows ADFdi upload as the only completion route was
therefore not supported. The earlier and later observations, together with the
source, support asynchronous grant processing. No tenant-wide maintenance job
was invoked in these experiments. Its timing and effective user access were
not established.

### REST and metadata verification

[26D Financials](https://docs.oracle.com/en/cloud/saas/financials/26d/index.html)
was the latest public release checked again for this extension. The exact SVS
spreadsheet topic was accessible in
[26B](https://docs.oracle.com/en/cloud/saas/financials/26b/faigl/using-the-manage-segment-value-security-rules-spreadsheet.html),
not in the attempted 26D location. It supports the distinction between literal
range/pattern criteria and exact-value criteria, and today-or-future policy
start dates. The target remains a newer internal release, not public 26D.

The [26D valueSets REST reference](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-valuesets-get.html)
and [value child resources](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-value-sets-values.html)
provide the documented lookup family. Live GETs verified value-set code,
INDEP/VARCHAR2/security-enabled/length facts and enabled value dates/summary
flags. The tested target rejected projection of ValueSetId; use its returned
item key for the value child path instead. Name-based role lookup again returned
an inactive legacy and an active current identity, supporting explicit active
filtering rather than first-result selection.

No complete public REST contract for CoA/segment-to-value-set plus exact account
tree/version/parent lookup was established. Root/describe catalog results are
not evidence that no such API exists anywhere. The conditional SQL adapter
contract in policy-metadata-lookups.md is explicit and remains a deployment
dependency. All three parameterized SELECT statements were executed successfully
against the authorized database, whose identity and baseline facts were matched
to the selected Fusion export. No database write was performed.

### Direct experiment and coverage boundary

A successful target task export supplied the exact 17-column policy header.
A delta package preserved metadata and all CSV headers, populated only new
policy conditions, and kept assignments/CoA-options/usage CSVs header-only.
The import completed successfully for **10 new policies / 11 conditions**:
all nine operators, plus a two-condition EQUALTO policy. Dates were finite and
future. Database SELECT readback and a subsequent complete FSM export matched
all requested business fields. Existing policies, assignments and companion
configuration were unchanged in the readback comparison.

The first verification export failed with JBO-26022 for SVSPoliciesEOImpl and
omitted required CSVs. A separately authorized fresh export succeeded; the
import was not repeated. This environment failure must not be mistaken for a
missing definition or permission to shuffle columns. All newly tested rows
still had blank grant/status at verification, so the observed outcome was
**definition_imported_pending_grant_processing**, not grant-ready or usable access.

This demonstrates the direct FSM mapping and package shape, not a completed
end-to-end FSCR runbook/Data Loader run of the new branch. Negative behavior is
specified for preflight review; invalid rows were not deliberately imported.
The Markdown graph is compiled and statically checked separately. Conditional
SQL execution, environment binding and privilege handling require a separately
selected upstream route; the local task nodes check supplied evidence only; this change does not ship a generic DB client.

### Assignment import with pending grant processing

On 2026-11-27, a controlled test on the same 27.04 target continued a combined
request after policy-definition import. The policy contained two EQUALTO
conditions. Independent SELECT-only DB readback showed null STATUS_CODE and
GRANT_GUID on both rows and no matching assignment before the assignment load.

The normal FSCR Data Loader route submitted a delta with exactly one new
assignment and all companion CSVs header-only. FSM completed successfully:
one assignment processed, zero policy rows processed, zero failed rows and zero
warnings. Independent DB readback found exactly one matching assignment with
the requested user, policy, business function, context, access and dates. Both
policy rows still had null STATUS_CODE and GRANT_GUID after assignment creation.
No policy status/grant values were synthesized, and no verification export was
used as the acceptance criterion. Exact package hashes, process references and
before/after SELECT evidence remain in the private project test artifacts.

This demonstrates that populated grant/status fields are not prerequisites for
creating an assignment record in the tested FSM path. The assignment resolver
and combined flow therefore no longer wait for SUCCESS/nonempty GrantGuid when
these fields are blank. All other validation and Data Loader gates remain.
An explicit processing ERROR was not tested and remains a diagnostic blocker.
This result does not establish effective access, synchronization timing, or
behavior on every Fusion release; record creation and grant processing are
reported separately.
