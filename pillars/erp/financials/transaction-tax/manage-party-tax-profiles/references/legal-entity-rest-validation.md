# Legal Entity validation through Financials REST LOV

Use this read-only owning-Legal-Entity check after identity intake and before preparing a missing LE Party Tax Profile. Use the selected target and `core.fusion-api.rest-api-client` with OAuth and `REST-Framework-Version: 9`. Read the shared client instructions first. Existing profiles already verified under the task's skip contract do not require a redundant create dependency check. No application-page LOV or BOSS call is required.

```http
GET /fscmRestApi/resources/11.13.18.05/legalEntitiesLOV
```

Pass separate client query parameters:

```text
q=Name='<exact escaped legal entity name>'
fields=LegalEntityId,LegalEntityIdentifier,Name,PartyId,EffectiveFrom,EffectiveTo
onlyData=true
limit=100
offset=0
```

For an explicitly supplied identifier use `q=LegalEntityIdentifier='<exact escaped identifier>'` instead. If both name and identifier are supplied, constrain/check both; do not silently replace a supplied identifier or select by name alone. Escape embedded apostrophes by doubling them, and let the shared client URL-encode parameters. Preserve identifiers as text and internal IDs exactly, without floating-point conversion. LegalEntityId, LegalEntityIdentifier and PartyId are different attributes.

Retrieve every filtered page through `hasMore=false`, keeping filters/projection/context stable and checking offset/count/progress. Compare exact supplied identities locally; deduplicate repeated identical LegalEntityIds only if their identity facts agree. One distinct exact match: automatically use that LE and its returned nonblank LegalEntityIdentifier, without asking the user to re-enter or confirm it. Multiple distinct matches: show Name, LegalEntityIdentifier, LegalEntityId and effective dates and ask the user to select the intended LE. Then revalidate the selected identity against all supplied constraints. Never select the first match. If the selected LE has no usable identifier, ask for correction or supported resolution evidence; do not substitute PartyId or LegalEntityId.

Retain EffectiveFrom and EffectiveTo and check any applicable requested/source-backed as-of context. Null boundaries are unspecified/open, not missing identity. Do not introduce an active-only rule or copy BU-only effectiveDate parameters/finders into this contract. The documented resource supports date attributes as queryable fields; its dates alone do not establish PTP eligibility.

Complete zero results means no authorized visible match, not proof of global absence when security coverage is unknown. Ask for corrected identity/access evidence, skip or stop. An auth/access error, transport/server error, malformed response, conflicting identity facts or incomplete pagination blocks preparation; never report these as absence or bypass them with a UI/alternate API. Follow the core bounded authentication recovery and existing account workflow.

Keep PTP existence separate: use fresh same-task FSM CSV export and the canonical existing-profile/verified-zero-row rules. This LOV validates the owning LE, not its PTP. Preserve LegalEntityIdentifier as the portable FSM create key; returned PartyId and LegalEntityId are reference/verification evidence, not new CSV inputs. FSM LegalEntityVO alternate-key resolution, offline adapter checks, Task Hook and Data Loader exact-package approval remain in force. No direct REST create or prerequisite creation is introduced.

Retain input identity, environment, retrieval time, exact request/query, complete pages, canonical LE and identifier, effective-date observations, selection confirmation when needed and separate PTP outcome. Reuse unchanged applicable verified mappings while retaining provenance. No live target result is implied by this authoring change.

Source: [Oracle Financials 26D — Get all legal entities](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-legalentitieslov-get.html). The documented route supports queries by Name, LegalEntityIdentifier, LegalEntityId, PartyId and effective-date attributes. USER-LE-REST-PREFLIGHT-20261115 requests this integration; target privileges/response and live eligibility remain to be verified.
