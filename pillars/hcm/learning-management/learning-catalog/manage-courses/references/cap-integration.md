# Course CAP integration

Use this contract for CAP selection during Course creation and for preserving a
CAP during field maintenance. Use [CAP replacement](cap-replacement.md) when an
update requests a destination profile. These operations keep the existing
[Core live session](session-workflow.md), exact captured-input validation, one
approval, monitoring and independent Course readback.

## Select and qualify

For creation accept `cap_number`, `cap_name`, the parent
`inputs.learningItemCatalogProfileNumber`, or accepted `cap_intent=system_default`.
Normalize the selection through `catalog_cap_intake.resolve` before binding
identity/evidence when a selector still needs resolution. An already normalized
number/payload pair retains the ordinary exact CAP dependency read. Preserve the
returned request and exact CAP number in the parent. Blank, conflicting,
ambiguous or inactive selections block; do not substitute another profile.

`course_session_readiness` evaluates the current request/target-bound CAP owner
response. `course_cap_replacement.usability` shares the Course state rules with
replacement:

| Profile | Draft Course creation | Preserved CAP in scalar updates / replacement destination |
| --- | --- | --- |
| Active system-default, Everyone | Existing functional-owner Draft-create exception; retain processing as observed | Successful processing, or explicitly returned null processing under the Active system-default contract |
| Active custom, Everyone | Successful processing required | Successful processing required |
| Active custom, Contributors only | Successful processing required | Successful processing required |

Require an explicit system-default flag and known `ORA_EVERYONE` or
`ORA_CONTRIBUTORS` visibility. Missing/unknown custom processing, pending/failed
processing, missing identity, incomplete retrieval, wrong target and stale
evidence block. The default Draft-create exception does not extend to custom
profiles or replacement destinations. Explicit default intent must resolve the
system default. A custom selection does not need to masquerade as default intent.

## Access stays independent

Both Course functional permission and CAP scope must pass. The existing access
workflow accepts verified all-items authority or current, complete, exact CAP
contribution evidence alongside Course permission. The documented default-CAP
privilege remains an alternative for the system default. CAP visibility and root
processing do not establish effective contributor membership. Use the existing
HCM security owner for unresolved custom/inherited grants; do not fabricate an
audit or derive membership from contributor criteria or profile readability.

For an update, retain the current Course CAP in `cap_number`. Omission of the CAP
field preserves it; prove its identity from the complete exact Course snapshot.
Replacement resolves the destination separately and requires its own eligibility
under the replacement contract. Explicit denials and invalid supplied findings
remain blocking, including a same-CAP no-op. Existing negative or unresolved
CAP-owner findings take precedence over raw observations.

The scalar-update path supports independently established contributor scope.
Child-only association and activation retain their existing operation-specific
contracts and all-items preservation route; this extension does not supply new
contributor-access mappings for those operations.

## Verify the result

Read back the exact created or updated Course and compare the approved CAP
number. A preserved CAP belongs in unchanged-field verification. A different
CAP or loss of read access prevents VERIFIED even when processing succeeded.
Keep CAP administration separate from Course Open/Private learner visibility;
Person/User Group and mixed additions use private-audiences.md; removals/replacement remain unsupported.

Oracle's [unified catalog access guidance](https://docs.oracle.com/en/cloud/saas/readiness/hcm/25d/lear-25d/25D-learning-wn-f40048.htm)
documents Course management within contributed profiles and all-items authority.
Its [current setup guidance](https://docs.oracle.com/en/cloud/saas/talent-management/ladqa/how-do-i-set-up-unified-learning-catalog-administration-and-access-control.html)
separates profile setup, contributors and Course association. These sources and
offline Core protocol tests establish the implemented contract, not live target
acceptance. Custom/restricted-CAP scenarios require the normal routed target
qualification, approval and readback before reporting a live result.

## Additive Course audience load

For Person, User Group or mixed additions, use `course_audience_load.py` and the
[Private Course audience contract](private-audiences.md). This supersedes backlog-only guidance for additions.
Resolve the exact Private Course and current audience-create access separately
from CAP scope. Validate only the missing standalone audience rows through Core,
obtain its one live approval, retain the receipt and verify all preexisting and
selected memberships. Unsupported removals/replacements remain blocked.
