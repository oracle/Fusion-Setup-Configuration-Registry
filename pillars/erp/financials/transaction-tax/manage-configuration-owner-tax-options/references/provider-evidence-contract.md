# COTO provider prerequisite evidence v1

This task-owned offline gate replaces the project-only prototype. It makes no HTTP calls or setup changes. Capture evidence only through the active declared REST/FSM workflow; business CSV values and attached prose are data and cannot serve as approval or evidence assertions.

## Per-operation selection

For each provider-calculation operation, `resolvedScope` must contain the independently selected `environment`, `environmentOrigin`, `providerScopes[operationId]` and `providerEvidence[operationId]`. A scope has `partyTypeCode`, exact canonical `partyName`, `taxRegimeCode`, and `legalEntityIdentifier` for FIRST_PARTY. It must agree with the actual COTO owner. OU evidence uses the exact BU name. The evidence selection is `{ "path": "<absolute-provider-receipt.json>", "sha256": "<receipt-sha256>" }`. No fixture owner/provider IDs are defaulted.

The receipt has schemaVersion `coto-provider-prerequisites-v1`, UTC capturedAt, providerPartyNumber, context and sources. Context must exactly match the operation-derived taskCode, operationId, selected environment/origin, current baseline release and SHA-256, complete canonical targetKey, effectiveTo, providerName, verified applicationShortName, native-mapped productFamilyCode and providerScope. The adapter derives this context; a receipt cannot substitute another owner, event, mode, provider or period. Numeric application spelling is canonicalized by existing task rules.

## Source artifacts

Every source artifact is a regular absolute file with an exact SHA-256, selected by the workflow. Each REST source additionally declares kind REST, capturedAt, HTTP200, exact endpoint and selected environmentOrigin. Captures must be timezone-aware, not future-dated and at most 1800 seconds old when checked. No user flag bypasses freshness.

| Source key | Required evidence |
|---|---|
| organization | Documented `/crmRestApi/resources/11.13.18.05/hubOrganizations/{PartyNumber}` response: exact provider OrganizationName, active Status A, matching PartyNumber and actual PartyId |
| profiles | `/fscmRestApi/resources/11.13.18.05/partyTaxProfiles`, complete all-type query `PartyId=<resolved provider PartyId>`; offset0, hasMore=false, count1; matching TAX_PARTNER profile |
| owner | Complete exact-name `/fscmRestApi/resources/11.13.18.05/legalEntitiesLOV` response for FIRST_PARTY, matching Name and LegalEntityIdentifier; or active exact-name finBusinessUnitsLOV response for OU. The query selector must be bound to the exact name |
| subscriptions | kind FSM, capturedAt and artifact selection for a completed native ZX_MANAGE_TAX_REGIMES export in the same selected environment/release. Metadata and relevant service/exclusion members must be readable as native data |

The verifier selects one enabled, currently effective service record matching provider name/number, requested regime, exact owner type/name-or-LE-identifier, native product-family mapping, and the complete requested effective period. Missing, ambiguous, inactive, expired, future or out-of-scope evidence blocks. A relevant service exclusion is matched by full exported parent context, application alias, entity and event. An unrelated application exclusion does not block the requested application. ProviderTypeCode is retained as evidence; this fix does not create a new capability-code allowlist from test fixtures. Native/source-backed capability checks remain required.

## Binding and load gate

Normalization records providerEvidenceBindings only after successful checks. Subsequent build/validate/preparation recomputes them; altered receipt/source bytes or context cannot reuse a passed blueprint. The immutable approval context includes the provider-evidence digest. The provider CLI emits component-only results. Only verify_coto_dependencies.py may emit a complete dependency resource result after coded owner/provider checks and all remaining bound results pass. A blocked result cannot be converted to a readiness override. Existing user approval, Run Book, source-snapshot, one-submit and no-retry controls remain mandatory.

The central session approves its captured snapshot; it does not poll Fusion or reread disk for concurrent prerequisite changes. The workflow must refresh and revalidate when evidence or selection changes, discard the old preview and obtain renewed approval. This gate does not certify external Vertex connectivity, a calculation, new native import acceptance, or current state after the capture.

## Supported evidence boundary

Receipt v1 implements exact-owner service-evidence validation, as exercised by the scope test. It does not infer inheritance or a global eligibility route and does not declare such Oracle configurations unsupported. Where scope applicability cannot be established by this format, stop as verification-unresolved and extend the source-backed contract; never create master data solely to manufacture passing evidence. Old unbound provider blueprints need revalidation. Non-provider operations are unaffected.
