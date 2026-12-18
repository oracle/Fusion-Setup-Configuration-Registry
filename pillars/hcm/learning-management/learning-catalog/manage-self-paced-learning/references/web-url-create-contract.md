# One new Self-Paced Learning item with URL content

Prepare supported URL creates through current target checks and normal Core
approval under [URL publication and recovery](url-publication-lifecycle.md).
No prior successful create or developer-machine publication proof is required.
Disclose publication risk and independently verify the actual outcome. Accepted
receipts retain their original recovery contracts; never automatically replay.

This narrow correction replaces the blanket `LC-CHILD` result for a new parent
and one new Web URL content record. It introduces no mutation or permission
provider. Other child operations keep their existing eligibility contracts.

## Retained input

Use task `manage-self-paced-learning`, operation `create`, and route `data_loader`.
Keep the existing environment, host, principal, Run Book and row identity.
Within `inputs`, retain `learningItemNumber`, `content_format_intent: "Web URL"`
and `content_url` (an absolute HTTP(S) URL without credentials). The aliases
`content_format` and `sourceLaunchURL` are accepted only when supplied values
agree. A single object in `inputs.content` may carry the same content fields
and an optional exact target `type` code. `displayMode` and
`autoLaunchOnPageOpen` are also supported when current child metadata and the
registered template confirm writability and the advertised LOV resolves the
exact enabled value. Auto-launch accepts Y or N. Conflicting aliases block.

An optional `application_navigation_url` records administration navigation only.
It never defaults `content_url` or `sourceLaunchURL`, proves learner content
readiness, or changes the Data Loader route.

Use [local URL format validation](url-reachability.md). Do not access the URL.
License, authentication and network restrictions do not block creation of a
syntactically valid learner link. Preserve the exact source and display mode.

Do not silently drop extra content rows, binary references, replacements or
additional children. Keep `scope.new_children` and `scope.content_readiness`
true. Omitting or falsifying these flags does not bypass content detection.
Other fields such as title, visibility, profile and DFFs retain their existing
owners and validation rules.

## Evidence and collection

`scripts/self_paced_content_contract.py` at the catalog level consumes the
existing owner's exact registration, UCM template, component attributes and
root Describe. Require parent and content Create actions, the registered
`content -> learningSelfPacedItems` relationship and matching URL/type/action/
item-number columns. Resolve `content.type` through its exact `lov.childRef`
and matching item LOV link. Only a same-origin advertised commonLookupsLOV
LookupTypeFinder route is accepted; all pages must be read. Require exactly one
enabled, currently valid Web URL or Web link meaning (both are accepted labels
for this URL-only intent). Multiple matching values block. When compact LOVs
omit enabled status, read the exact code through the existing Apps Common
Lookups `commonLookups/{lookupType}/child/lookupCodes` owner route; do not infer
enabled from LOV membership. No code or lookup type is hard-coded.

The resulting `child_eligibility` observation uses provider
`learning-catalog.manage-self-paced-learning`, source
`self_paced_content_contract.collect_observation`, the existing binding and
15-minute maximum evidence lifetime, and named capability findings. Missing,
conflicting or stale evidence stays unverified. Out-of-scope requests remain
unsupported. A JSON assertion by a caller is not provider evidence.

## Final artifact

Invoke final catalog preflight with the actual `--artifact` DAT or single-DAT
ZIP and its `artifact_sha256` in the bound request. Require exactly one parent
and one content data row, both `MERGE` with `RestAction=POST`, referencing the
selected `learningItemNumber`. The content row contains only that reference,
`RestAction`, the resolved `type`, exact `sourceLaunchURL`, and only the
explicitly requested and validated URL options. Omit child
`status` and `autoCommit` for parent deep insert. Header-only sections are
permitted; additional populated sections require their separate contracts.
Changed bytes, extra rows, wrong references, altered URLs/types or differing
actions block. Artifact content absent from retained intent also blocks.

Local URL format, target content compatibility, public visibility, parent field values,
CAP readiness, duplicates, DFFs, functional access, loader access, the parent
write-contract checker and the complete Task Hook remain separate gates.
Bind local format findings to the exact retained input/request and freshness
envelope. Do not infer learner entitlement, destination availability or playback.
Eligibility success alone does not mean ready for approval or created in Fusion.
The single exact-artifact approval and submission remain unchanged. Learning
orchestration automatically selects post-load status checks every 30 seconds
and declared readback, with the stop option. No automatic retry or REST fallback.

Existing-item content readiness uses the SPL snapshot contract. A content_readiness flag alone never selects this create-only eligibility checker.

## AICC launch URL

Choose explicit intake source kind `AICC URL` and retain
`content_format_intent: "AICC URL"`. AICC is not inferred from the address and is
never substituted with Web URL. The parent format is resolved separately; use
the accepted Online Course choice for an AICC course. Resolve exactly one current
enabled HACP meaning through the advertised content-type lookup; persist the
source intent with its capability evidence. A Web-link finding cannot qualify
AICC. Missing, disabled, ambiguous or mismatched findings block only that item.

Use the same Core Data Loader session for one parent and one content row with
the qualified HACP type and exact `sourceLaunchURL`. Do not fetch the learner
site, invent mastery scores, or write child status/autoCommit. AICC URL launches
in an external player; embedding overrides are rejected. Any explicitly supplied
external display setting must still pass current metadata/lookup qualification.
This route creates a launch URL; uploaded AICC ZIPs retain the file route.

After load settlement, independently verify the generated parent identity,
qualified AICC type, exact URL, content Active with server-derived autoCommit P,
external display mode, publication state and
applicable processing evidence. Loader success alone does not establish any of
these. Existing-item maintenance retains its own qualified content contract.

Source: [Oracle AICC URL support](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26a/lear-26a/26A-learning-wn-f42320.htm)
and the current target registration, Describe and enabled lookup. AICC capability
does not authorize profile changes or establish learner licensing/playback.

AICC URL readback retains the server-derived `autoCommit: P`; Web URL and existing maintenance retain `Y`. These are verification expectations, never additional write fields. The retained target-qualified DLContentPostCreateRule.populateHacpURLContent sets P and marks the launch-URL ingestion complete synchronously; current controlled AICC creation confirms the same result.

For multiple items, the [batch adapter](batch-creation.md) validates the whole captured source and each member projection. The one-parent/one-content checks above apply per member, while all members share one Core approval and load. Unknown, missing, changed or mislinked rows block the combined preview.
