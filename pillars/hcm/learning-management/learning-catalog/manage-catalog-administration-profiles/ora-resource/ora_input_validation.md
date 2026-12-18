# CAP input and operation selection

Authority: packaged Learning Catalog behavior, accepted project decisions and the local proposal contract. Current conflicts and evidence limits are in references/requirements-coverage.md. Examples are not fixed configurations. Future write contracts remain in the task metadata and references/runtime-contract.md; their current executable behavior is refusal, not incomplete execution.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CAP-NATIVE-INPUT | step | 760 | validate_input | passed->CAP-NATIVE-OBSERVE | CAP-SELECT | stop | Native file qualification only: exact active CAP number, confirmed target, selected canonical person IDs, person-number or work-email kind; private headerless CSV and no replacement |
| CAP-LQ-INPUT | step | 710 | validate_input | passed->CAP-LQ-OBSERVE | CAP-SELECT | stop | Explicit user disposable-only qualification waiver bound to exact environment, number, stable ID and name; activate/deactivate/unused-delete only; no default/provider-bound CAP, replacement, mixed edit or general rollout |
| CAP-LIFE-INPUT | step | 610 | validate_input | passed->CAP-LIFE-OBSERVE | CAP-SELECT | stop | Explicit activate/deactivate/delete intent, exact stable number, confirmed configured target and optional expected state/replacement; no raw status, mixed changes, headers or caller URL |
| CAP-LIFES-INPUT | step | 650 | validate_input | passed->CAP-LIFES-EXECUTE | CAP-SELECT | stop | Integrity-checked owner-only private lifecycle preview and exact immediate approval; source/project binding and five-minute expiry; no approval transfer |
| CAP-LIFEV-INPUT | step | 680 | validate_input | passed->CAP-LIFEV-CHECK | CAP-SELECT | stop | Original private lifecycle preview and saved attempt; expired approval may verify but never submit; fresh attributed reports bound to this original operation |
| CAP-SELECT | decision | 10 | validate_input | draft->CAP-PROPOSAL;read->CAP-R-VALIDATE;inspect->CAP-CHECK-VALIDATE;profile->CAP-I-VALIDATE;prepare->CAP-CREATE-VALIDATE;update_prepare->CAP-UPDATE-VALIDATE;batch_update->CAP-BATCH-INPUT;native_file->CAP-NATIVE-INPUT;person_add->CAP-PERSON-INPUT;person_remove->CAP-PERSON-INPUT;person_load->CAP-PDL-INPUT;person_verify->CAP-PDV-INPUT;organization_read->CAP-ORG-INPUT;security_assess->CAP-SEC-INPUT;security_handoff->CAP-SECH-INPUT;security_complete->CAP-SECC-INPUT;lifecycle_loader_qualification->CAP-LQ-INPUT;lifecycle_prepare->CAP-LIFE-INPUT;lifecycle_submit->CAP-LIFES-INPUT;lifecycle_verify->CAP-LIFEV-INPUT;write->CAP-WRITE-BLOCK | none | stop | Dedicated operation preparation; raw mutations still select refusal |
| CAP-SEC-INPUT | step | 530 | validate_input | passed->CAP-SEC-ASSESS | CAP-SELECT | stop | cap_security_plan validates explicit security choice, confirmed target, proposal revision, pseudonymous accounts and scopes; CAP-only bypasses contributor-security evidence; no external reads |
| CAP-SECH-INPUT | step | 560 | validate_input | passed->CAP-SECH-PREPARE | CAP-SELECT | stop | cap_security_handoff reassesses fresh qualified missing assignments, exact active private identities and current additive UserRole contract; no source creation on unresolved input |
| CAP-SECC-INPUT | step | 590 | evaluate_result | passed->CAP-SECC-DONE | CAP-SELECT | stop | cap_security_completion checks frozen decision integrity, fresh target-bound stage reports, exact source receipt and actual contributor persona suite; no status queries, polling or probes |
| CAP-ORG-INPUT | step | 500 | validate_input | passed->CAP-ORG-READ | CAP-SELECT | stop | cap_organization_discovery validates country/department/business_unit/legal_employer, exact optional name, shared configured target and existing project binding; no arbitrary paths, payloads, date overrides or write readiness; no new Run Book required |
| CAP-PDV-INPUT | step | 470 | validate_input | passed->CAP-PDV-READ | CAP-SELECT | stop | Integrity-checked private contributor preview, exact bound existing CAP and expected identities; read authorization only |
| CAP-PDL-INPUT | step | 430 | validate_input | passed->CAP-PDL-OBSERVE | CAP-SELECT | stop | Existing active non-default CAPs with explicit per-parent person selections; batch_plan/evaluate_batch combine compatible CAPs in one session; up to twenty CAPs, twenty selectors per CAP and twenty new rows per load; private input; no new parent, files, removal or root changes |
| CAP-PERSON-INPUT | step | 390 | validate_input | passed->CAP-PERSON-OBSERVE | CAP-SELECT | stop | cap_direct_person: add with one explicit selector or remove_person with exact criteria_id and person_id from complete baseline; stable CAP number; no file changes, email or caller URL |
| CAP-BATCH-INPUT | step | 350 | validate_input | passed->CAP-BATCH-OBSERVE | CAP-SELECT | stop | cap_batch_update: exact number, confirmed target and explicit name/description/visibility replacement; no caller URL or other mutation |
| CAP-I-VALIDATE | step | 260 | validate_input | passed->CAP-I-PREREQ | CAP-SELECT | stop | inspect-profile: exact-number only, confirmed target and read headers, no child selector or payload |
| CAP-PROPOSAL | step | 20 | validate_input | passed->CAP-P-DEFAULT | CAP-SELECT | stop | Offline proposal or contributor intake only; no external source reader |
| CAP-R-VALIDATE | step | 100 | validate_input | passed->CAP-R-PREREQ | CAP-SELECT | stop | Exact lookup or unfiltered listing only |
| CAP-CHECK-VALIDATE | step | 160 | validate_input | passed->CAP-CHECK-PREREQ | CAP-SELECT | stop | Read-only write-contract inspection; no data payload or caller endpoint |
| CAP-CREATE-VALIDATE | step | 220 | validate_input | passed->CAP-CREATE-EVIDENCE | CAP-SELECT | stop | cap_create_session evaluates captured root POST rows, intended fields, current evidence integrity and target/project/task identity; setId uses cap_set_policy with current effective profiles, conditional default or accessible Set plus loader mapping; no approval or submission |
| CAP-UPDATE-VALIDATE | step | 300 | validate_input | passed->CAP-UPDATE-EVIDENCE | CAP-SELECT | stop | Sparse root PATCH preparation: immutable identity, name/description/visibility allowlist and explicit baseline/diff; no-op stops without a load |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Proposal ownership and provenance | cap_proposal.draft requires known content groups and source references. Omitted create visibility defaults to Everyone with disclosure; omitted update visibility remains unchanged. Ownership and contributors are optional root-create context, not an access-attestation gate. Preserve supplied text and provenance; reject conflicting choices and duplicate exact names. | draft/revise |  |
| Proposal limits | name<=250, description<=4000; no silent trim/truncation. Local proposal is not deployed schema evidence or write approval. | draft/revise |  |
| Local contributor input | cap_contributors accepts strict one-column personNumber/email CSV or headerless comma/newline text lists including mixed identifiers. Preserve zeros/case, report invalid entries and exact/canonical-alias duplicates separately. Office text extraction retains provenance; no macros/formulas/OCR. Syntax/counts do not prove person access or a Fusion attachment format. | draft/revise |  |
| Read shape | cap_workflow.validate_read_request requires confirmed HTTPS origin, exact environment identity, GET, root/describe allowlist, framework9 and optional supported Accept-Language. No body, custom auth/header, children or as-of date. | retrieve/list |  |
| Exact selector | One nonempty text name<=250 or number<=2000 local safety bound, additionally honor advertised maxLength; displaySize30 is not maxLength. Optional expected ID text; reject unverified query literals; finder rejects comma/colon/equals. | retrieve/inspect-profile |  |
| List input | Explicit list mode; no name/number/expected ID. Default100 rows/page,20 pages,2000 rows,120 seconds, metadata60 seconds. Limits stop honestly; no fabricated total on partial results. | list |  |
| Contract inspection input | mode contract; only confirmed environment/host pair and read-header allowlist; reject selectors, body, arbitrary paths and approval fields. cap_workflow uses the existing shared GET CLI for fixed metadata only. | inspect-write-contract |  |

## Current CAP business-intake decisions

Use references/business-behavior.md for proposal completeness, per-profile counts,
organization evidence, default reuse and role guidance. Missing ownership
boundaries require clarification; known groups permit a partial proposal without
a contributor roster. Count-only evidence never enables a contributor write.
Security assessment and private additive UserRole preparation use the local
security branches and references/security-provisioning.md. Assignment delegates
to the existing Common provisioning workflow; no direct CAP grant API exists. These are proposal rules, not added
Fusion routes or permission to bypass the existing task execution graph.
