# Business Unit validation through Financials REST LOV

## When and how to call

Use this read-only owner-reference check for BU Party Tax Profile preparation after identity intake and before constructing a missing-profile candidate. It does not apply to LE or THIRD_PARTY/SITE. Keep the task's existing verified-profile skip behavior. Resolve the selected environment/project and read the shared REST client instructions before calling it; use standard OAuth and `REST-Framework-Version: 9`. Do not use BOSS or an application-page search.

```http
GET /fscmRestApi/resources/11.13.18.05/finBusinessUnitsLOV
```

Pass these as separate query parameters through the core client:

```text
q=BusinessUnitName='<exact escaped BuName>'
fields=BusinessUnitId,BusinessUnitName,ActiveFlag,LegalEntityId,PrimaryLedgerId
onlyData=true
limit=100
offset=0
```

Escape an embedded apostrophe in an exact string literal by doubling it, and let the core client URL-encode parameter values. Do not interpolate raw business text into a shell command or assume a keyword finder means exact matching. Compare `BusinessUnitName` with every supplied name locally. If a verified target BU ID is also supplied as supporting evidence, compare it too; it is not a replacement for the task's portable FSM identity.

The resource documents optional `effectiveDate=YYYY-MM-DD`. Use it when an explicit requested or reviewed as-of date applies; otherwise retain the default/current request date context. Do not invent a date or add a business-function/Intent finder restriction from another setup task. Retain returned `ActiveFlag` and the effective-date context. An inactive BU is not a missing BU: disclose it and apply an activity/date restriction only when the request or reviewed task policy requires it. Do not silently filter to active rows before detecting identity ambiguity.

## Complete and unique identity

Retrieve every filtered page until `hasMore=false`. Keep environment, query/filter, projection, date, language/security context and ordering stable; check returned count, offset and progress. Retain raw page counts and deduplicate repeated identical BU IDs only after checking their returned identity facts agree. When exactly one distinct BU matches the exact name, automatically select it without user confirmation. For multiple distinct exact-name BU IDs, show the available BU IDs, names and verified enterprise/context details, and ask the user to confirm the intended BU; do not choose the first match. Conflicting observations require correction before selection. Keep IDs as exact decimal values/strings, never floating point.

One exact canonical BU gives `BU_REFERENCE_VALIDATED_ONLY`, with `BusinessUnitId`, canonical `BusinessUnitName`, activity/context observations and provenance. It does not set whole-task readiness or approve a load. Complete zero visible matches means no authorized visible BU match; do not claim global nonexistence if data-security coverage is unknown. Ask for corrected identity/access evidence, selection, skip or stop as appropriate. A 401/403, transport/server error, malformed response or incomplete page sequence is `BLOCKED`, not absence. Follow the core bounded auth recovery; never switch APIs, UI or credentials to bypass denied access without the appropriate user/account workflow.

## Enterprise and PTP checks remain separate

This documented response has no `EnterpriseId`. Obtain the target enterprise from separately verified same-target BU/enterprise evidence or an applicable reviewed environment-bound crosswalk, and reconcile it with the selected BU. For a unique exact-name BU, automatically use its associated EnterpriseId from this verified evidence or mapping; no separate enterprise confirmation or manual entry is required. For multiple matching BUs, obtain the user’s BU selection first and then automatically use the verified enterprise associated with that selected BU. Reuse an unchanged verified mapping before asking the user. A supplied target EnterpriseId that passes validation of its value and its association with the resolved BU must be used directly without confirmation; ask only for unresolved or conflicting evidence. A supplied/remembered number without provenance is not verification. The EBS source BusinessGroupId mapping rules remain in the canonical skill. Never infer that `BusinessUnitId`, `LegalEntityId`, `PrimaryLedgerId` or an EBS source ID is the target `EnterpriseId`.

Accept `EnterpriseId`/`enterpriseId` or `business_group_id`/`BUSINESS_GROUP_ID`/`BusinessGroupId` from verified **target Fusion BU evidence** as the enterprise value, normalizing the field name to FSM `EnterpriseId`. If both aliases are populated they must agree; otherwise block the conflicting identity. Preserve the value and target-BU/environment provenance. This alias rule does not turn an EBS source BusinessGroupId into a verified target enterprise; retain the source-to-target crosswalk requirement. No alias adds EnterpriseId to the finBusinessUnitsLOV response or resolves a value that was not supplied/retrieved.

Only after the BU reference and enterprise association are independently established can the existing adapter/FSM identity checks use `BuName + EnterpriseId`. If the REST result is unique but enterprise association is unresolved, record the partial result and ask only for the missing association evidence; do not mark full ownership validated. Do not choose the first enterprise or weaken existing ambiguity checks.

The BU LOV says nothing about whether its tax profile exists. Use the task's fresh same-task FSM export and existing-profile evidence rules for skip/create decisions. Keep portable `BuName`, target `EnterpriseId` and `PartyTypeCode=OU` in the supported FSM create contract; `BusinessUnitId` is reference evidence, not a new CSV attribute or a reason to fill `PartyId`. FSM's `BusinessUnitP.BuAltKeyByName` import resolver and row-warning handling remain authoritative for import. No direct REST PTP create is introduced for BU/LE.

## Evidence and verification boundary

Retain original BU input, selected environment/run and retrieval time, exact core GET/query, all pages/digests, canonical BU identity, security/date/activity observations, separate enterprise provenance and separate PTP existence outcome. Pass them to the existing task-validation/Task Hook flow with the exact FSM candidate. Offline adapter tests remain offline and are not live endpoint evidence.

Source: [Oracle Financials 26C — Get all business units](https://docs.oracle.com/en/cloud/saas/financials/26c/farfa/op-finbusinessunitslov-get.html). Documentation confirms `BusinessUnitName`/`BusinessUnitId` queryability, activity and effectiveDate, pagination and the listed response fields; it does not confirm target privileges, enterprise identity or PTP eligibility. The 26D page was unavailable during review; verify current target metadata rather than claiming release parity. USER-BU-REST-PREFLIGHT-20261115 requests this skill integration. No live call or target mutation was made for this authoring change.
