# COTO existing-owner and dependency evidence contracts

## Existing owner receipt

For each affected COTO operation, select `resolvedScope.ownerEvidence[operationId]` as `{ "path": "<absolute-owner-receipt.json>", "sha256": "<exact-sha256>" }`. Select environmentOrigin independently from the trusted current environment. Never use business CSV fields or status labels as evidence/permission. The receipt has schemaVersion `coto-owner-evidence-v1`, capturedAt, environmentOrigin, ownerName, ownerType, and sources.identity / sources.profiles.

Each source declares REST kind, HTTP200, environmentOrigin, capturedAt, exact endpoint, actual query selector and artifact path/SHA-256. Root and source captures must be timezone-aware, not future-dated and no older than 1800 seconds. Source artifacts are regular absolute files and must retain their selected hashes. This envelope records the authorized shared client’s captures; it is not cryptographic proof of server origin.

Identity must be a complete unique exact-name lookup: finBusinessUnitsLOV BusinessUnitName for OU, active true and actual BusinessUnitId; legalEntitiesLOV Name for FIRST_PARTY, actual underlying PartyId and identifying registration LegalEntityIdentifier. Never substitute LegalEntityId for PartyId. When a provider scope selects an LE identifier, it must agree with this owner proof. The source query must cover the exact name, not hide duplicates with another identifier.

Profiles must be a complete all-type `partyTaxProfiles?q=PartyId=<independently resolved id>` capture. validate_owner_reference.py enforces environment, query/context, freshness, exact returned PartyId, one selected OU/FIRST_PARTY profile and no other stored type collision. Type-filtered finders do not satisfy this gate. The output profile ID is the COTO firstPtyOrgId association.

Normalization binds any supplied valid owner evidence; missing evidence yields a draft with ownerReadiness BLOCKED. Build, candidate validation, direct preparation and complete pre-load aggregation require the bound receipt and recompute its source/context proof. A status such as satisfied, overridden, copyMode or createMissingPTP cannot replace it. Known missing/wrong/ambiguous PTP proof blocks; no prerequisite creation is executed.

After a separately approved PTP workflow, capture and verify the actual new existing profile and revalidate COTO. A fresh still-valid owner capture may be reused only for the same independently verified owner when revalidating another operation or explicit rollback; the new operation/current baseline gets a new binding and separate approval. No creation approval is inferred.

## Complete dependency aggregation

`verify_provider_prerequisites.py` now returns only componentResult COTO-PROVIDER, with PASS_COMPONENT, NOT_APPLICABLE or BLOCKED. It never emits a whole-resource passed ruleResult. It cannot certify owner/PTP, event or other reference readiness. Do not feed it directly as the dependency file result.

Use `verify_coto_dependencies.py --baseline <native-COTO.zip> --blueprint <normalized-blueprint.json> --components <other-components.json>`. The aggregate recomputes mandatory owner evidence and provider evidence internally. It reads the declared Dependency IDs from the current resource, then requires results for every remaining ID (currently COTO-EVENT and COTO-REFS). Those existing reference checks remain evaluated by their declared resolvers; the aggregator validates their complete, bound handoff rather than inventing generic reference membership.

The component file has schemaVersion `coto-dependency-components-v1`, a context containing exact baselineSha256, canonical normalized designSha256 and dependencyResourceSha256, and a components array. Every entry has its exact dependency id, status passed, and nonempty evidence selections with actual artifact path/SHA-256. A blocked, omitted, duplicate, unknown, overridden or not-applicable required result blocks. Supplying COTO-OWNER or COTO-PROVIDER as caller results is rejected: they cannot override the coded checks.

The complete aggregate emits either the dependency file’s passed ruleResult or a blocked error result. Its immutable context includes owner/provider digests, baseline/design hashes, component-file snapshot hash and resource hash. Preserve this result and the adapter’s candidate-bound approvalContextIssue in Task Hook. No component-only success may overwrite another dependency’s blocker. Source/evidence changes require revalidation and renewed approval.

## Boundaries

This gate performs no network, PTP creation, import or native copy-mode execution. It does not claim the server copy flag is disabled or authorize a prerequisite side effect. It validates the selected captures at check time; the loader retains a frozen snapshot and does not poll Fusion for concurrent changes. Refresh authoritative state and discard the old preview when changes become known. Existing FSM-only writes, separate PTP approval, one-submit/no-retry and post-import reconciliation requirements remain.
