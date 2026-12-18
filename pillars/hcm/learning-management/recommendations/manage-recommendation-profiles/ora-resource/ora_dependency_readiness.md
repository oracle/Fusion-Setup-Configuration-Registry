# Dependency readiness

Require the real selected Run Book/task/target, registered wlfRecommendationProfiles
ADF_REST/HCM adapter, usable current template/components, administrator and loader
access assessment. For supported administrator creation, apply the
[creation access policy](../references/create-access-policy.md) through the
existing task findings. A missing standalone privilege reader or permission
mapping is not a creation blocker; required current observations and applicable
known denials remain decisive. Complete checks at their declared steps without
requiring a later lookup before its node runs. Confirm the Grow profile option
through the shared profile-options skill;
confirm current lookup codes using REC-LOOKUPS. Explicit Name/Description/Comments/Recommend As/date/processing-rule/matching maintenance and separate audience maintenance
uses the [bounded maintenance contract](../references/profile-maintenance.md#name-and-description-execution).
For that operation, establish current administrator/loader access, exact existing
identity, supported update metadata and complete fresh preservation reads. Do not
reapply creation-only objective/audience eligibility to unchanged configuration.
Run these checks through the released task and declared Core providers before
preview. A supplied success flag is not live evidence.
If required evidence is absent, stop before preview. Do not grant privileges,
enable profile options, or create missing providers implicitly.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| REC-DEPENDENCIES | step | 20 | resolve_dependency | passed->REC-LOOKUPS;failed->REC-ERROR | REC-INPUT | stop | Every captured load |

## Current-role audience qualification gate

For a captured automatic resource or objective profile containing
`ORA_WLF_RECOM_POPLR_JOB` or `ORA_WLF_RECOM_TRND_CUR_ROLE`, stop before
preview if any criterion is `ORA_LEARNING_ORGANIZATION`. These combinations lack
qualified audience-to-role category mapping. Retain the qualification block until
the supported target contract establishes complete category resolution.
Do not bypass it by using a raw technical workbook instead of business mapping.
The local request and captured-row validators enforce this block, including
mixed audiences and mixed recommenders. A source patch alone does not establish
that the target was fixed; retain the block until deployed category resolution
and attributed recommendation generation have been verified.

For Directs, Organization and Analysis current-role criteria, use the
[current-role creation phases](../references/current-role-creation-phases.md).
Keep current identity, access, registered-template and exact Core approval checks
before creation. Complete destination expansion and effective job-profile
relation-type-2 coverage are processing outcomes, not prerequisites for saving
these native criteria. Preserve them as pending post-processing observations;
missing evidence cannot establish membership, categories or delivery.
Other current-role audience providers retain their existing pre-preview gates.
Neither local mapping nor a passed dependency node grants live readiness.

## Gap matching prerequisites

For objective profiles, use [objective prerequisites](../references/objective-prerequisites.md).
Apply its configuration and summary-history checks to REC-DEPENDENCIES; do not
require exhaustive per-recipient matching evidence before creation. The current-role
popularity gate above and work-system external-input requirements remain unchanged.

Apply [matching controls](../references/matching-controls.md) for every gap-based
resource profile. Qualify a fresh complete SITE read of Skills Enrichment through
the declared Core Profile Options reader; user-effective values do not substitute.
The local mapper requires input/context-bound captured evidence and never changes
the option. Before preview, validate control applicability, resource restrictions
and each effective value/default basis. After creation, verify saved root/child
settings and normal processing through the declared Core routes. Detailed
recipient gaps, curation, requiredness/proficiency, resource relations and synonym
outcomes belong to separately requested matching-behavior verification under the
[common execution flow](../SKILL.md#common-execution-and-completion); they are not
routine creation prerequisites. Do not use profile metadata or ESS success as
evidence that those matching effects occurred. The creation access assessment
above and exact Core approval remain required.

## Structured unresolved provider findings

For create requests at REC-DEPENDENCIES, run the pure
`recommendation_dependencies.evaluate(request)` before entering REC-LOOKUPS.
Without a versioned local policy it preserves legacy strict saved-list gates.
Local mapping/preparation passes the derived `savedListPolicy` as the second
argument. New ordinary Learning Item proposals also pass their derived
`nativeCreationContract` through the keyword `creation`; this checks staged
common-flow capabilities without demanding future results. Without that contract,
old native proposals retain their aggregate observation-route requirement;
Recommendations selection access is assessed at REC-LOOKUPS via the
[saved-list access adapter](../references/saved-list-selection-access.md), not
required as an unavailable provider before that node can run; strict saved lists retain
extraction/security parity and assignment-aware verification requirements. Native
saved-list current-role membership/relation-2 results are post-processing obligations.
The local policy argument does not authorize a Core call; do not manufacture it
from a runtime override or insert it into the Fusion payload. The selected
REC-LOOKUPS adapter uses the existing verified subject and Core GET callback.
Preparation returns its `savedListAccessRules` separately from dependency results;
a passed access subcheck never clears other required lookup or processing checks.
The versioned ordinary contract retains complete audience and profile-lineage
diagnostics as unavailable, outside routine creation acceptance; requests requiring
those diagnostics stay incomplete. See [native integration](../references/native-creation-integration.md). Native files retain their own
capability and readback-route gates. No caller-supplied flag or transcript can
satisfy these providers.
`recommendation_mapping` and local proposals retain `dependencyRequirements`;
`recommendation_prepare` returns per-profile `prePreviewDependencyRules`.
For current-role Directs, Organization and Analysis, proposals separately retain
pending `postSubmissionRequirements`, derived from the exact request and checked
again during proposal validation. This reuses the existing proposal phase contract;
it does not implement a population, Analysis execution or role-read provider.
User-group/current-role and existing maintenance guards remain unchanged.
No missing provider is invoked from this local node, and no later lookup is
required to have already run. Current identity/security observations still belong
to their declared workflow nodes; known denials remain decisive.

For a qualified transient observation, retain its earliest absolute
`validUntil` in local pillar evidence. Use the oldest required
observation, not the proposal creation time. Saved-list local qualification
exposes `validUntil` and `workerVerificationStatus: unverified`; these fields
are not a transport or security release. The native adapter checks the deadline
before sending existing Core rule fields and before requesting preview.
The current Core session expiry behavior remains authoritative for approval and
submission; no absolute evidence deadline is enforced after preview. Disclose
this limit in the findings. Expired local evidence requires fresh acquisition;
never replay a load automatically.


### Native-file dependency phases

`recommendation_dependencies.requirements` and `evaluate` cover pre-submit
capability, scoped identity/security, exact native key registration/captured-file
qualification and availability of supported configuration/linked-file readback routes.
Complete effective membership is a separate diagnostic, not a creation prerequisite. They do not require
persisted results for a profile that has not been created. Providers remain
unavailable until their owning acquisition contracts are qualified; caller
booleans, transcripts or owner registration evidence alone cannot activate them.
Both criteriaId links require the current text-key contract: correct LOCAL/PARENT surrogate types, ORA_VARCHAR and capacity for the exact nonnumeric captured token. Missing public exclusion flags do not block new 17-character keys. Exposed contradictions or supplied raw rows that do not establish N still block. Legacy 33-character captures retain their exclusion-proof and capacity checks.

New local proposals retain `postSubmissionRequirements` separately, bound to the
same immutable request and fingerprint. These are pending obligations, not passes:
exact Core preview/approval precedes submission; its receipt binds independent
configuration and linked-file metadata readback (`recommendation_contract.verify`), then
correlated processing must be observed through its qualified route. Complete
secured effective membership and delivery are separate diagnostics, retained as
provider_unavailable in new proposals and unverified during reconciliation. A
request explicitly requiring those diagnostics remains incomplete until observed.
Attachment persistence does not prove membership or delivery.
Old immutable proposals retain their original shape; no stored approval is
reconstructed. Missing/failed/partial post-submit results stay incomplete or
failed and require receipt reconciliation without automatic replay. This phase
separation enables no provider, upload, registration change or live operation.

New native-file proposals record `nativeFileDiagnostics` outside required creation
checks. It is recomputed from the request and cannot be edited into a pass.
Changed acceptance requirements require rebuilding old immutable proposals and
a fresh Core capture/preview/approval; no previous approval is migrated.

Native-file configuration acceptance follows Assignment-style metadata readback:
require generated criterion/destination/attachment identities, complete child
collections, the selected list type, FILE name and expected uploaded length, with
no attachment errors. Compare FileContents whenever supplied; malformed or
mismatched returned bytes fail. Omitted/null bytes leave exactBytesStatus
unverified and do not fail metadata acceptance. Processing and resulting learner
outcomes remain separately observed; never infer them from attachment metadata.

### Controlled file-configuration route

New exclusively native-file/SPECIFIC/Learning Item proposals derive version 3
`native_file_configuration_creation`. Its staged dependency result releases only
the static file-provider placeholder. The native host requires actual current
schema and exact Core capture, all ordered task findings, guarded duplicate
controls and Core preview/approval. Missing contracts retain the old block; mixed
providers and current-role-specific gates are unchanged. Follow
[native file integration](../references/native-file-creation-integration.md).

## Work-ticket input capability (40336477)

Ticket creation now retains an explicit unavailable reader/profile-mapping finding
in `recommendation_dependencies.requirements`. Local preparation is still possible,
but this finding cannot pass on a JSON flag. A trusted staged
`recommendation_external_inputs.Readiness` adapter may satisfy only this capability
part through `evaluate(..., ticket_reader=adapter)`. Current acquisition belongs
at the end of REC-LOOKUPS and must pass again at REC-GATE; no future observation
is required before its node runs. Preserve all other dependency findings and the
independent current-role/User group guard. The private target/provider remains
qualification-gated under [work-ticket readiness](../references/work-ticket-input-readiness.md).
