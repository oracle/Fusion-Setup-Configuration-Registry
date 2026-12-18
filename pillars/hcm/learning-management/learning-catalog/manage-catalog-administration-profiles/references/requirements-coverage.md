# CAP requirements coverage

Current scope is only section0.0 Manage Catalog Administration Profiles in the
Learning Catalog requirements baseline. This supersedes
the earlier standalone specification for business intake and proposal behavior. Historical
runtime evidence below remains historical, not a current target certification.

## October 5 intake decisions

User-approved pillar-local plan supersedes the temporary organization-discovery bypass. Unnamed organization boundaries
now select candidate discovery and confirmation; supplied labels remain labels.
Generic country LOVs do not establish operating footprint. Omitted create visibility defaults to Everyone with disclosure, per the latest
user correction and UI behavior; explicit restrictions remain preserved.
Contributors remain optional for root-only creation with visibility-specific warnings,
including when nominees are retained for a later stage. Live discovery and access
acceptance remain target-specific; security handoff now conditionally selects Common; no direct role executor is added by that security enhancement. The separately requested lifecycle extension is documented below.
Executor wording correction belongs to PM and is not changed here.

Historical revision 3 implementation decisions and executable test mapping are in
[operation coverage](task-operation-coverage.md). That table supersedes
historical mandatory-roster/access-attestation and separate-load statements.

| Requirement / PM feedback | Implemented locally | Remaining evidence or execution gap |
|---|---|---|
| Business intent, partial/complete proposals, generated names/descriptions | Existing versioned draft/revision helper retained; response projection includes business columns and actionable next step | Agent interpretation quality still needs fresh prompt evaluation |
| Flexible contributor input | Headerless comma/newline personNumber/email/mixed parser; strict CSV; separate selected-individual lookup/add/readback route | Native file upload and email identity resolution remain unqualified; intake parsing is not attachment processing |
| Readable attachments and mixed workbook | Bounded XLSX/XLSM cell text, DOCX paragraph text, PPTX ordered slide text; existing text/PDF readers retained | No OCR, Office layout guarantee, macro/formula execution or Data Loader workbook replacement |
| Counts and duplicates | Per-CAP exact duplicate and canonical-alias counts; partial/missing/ambiguous resolution distinct; count-only revision evidence | Resolver-supplied identities are not effective membership or permission proof |
| Organization-based setup | Shared GET LOV discovery and explicit selected-reference proposal path; old strict evidence adapter preserved | Target qualification and prompt acceptance recorded separately; available choices do not establish customer operating scope |
| Seeded default and default-only setup | Root flag-based review; broad-management plus Everyone required; inactive activation proposal; explicit new-profile choice retained | Root reads do not prove management suitability; dedicated lifecycle helper now conditionally supports activation; default suitability and target lifecycle qualification remain separate |
| Duty-role guidance | Contributor and all-items duties shown separately; no central membership fan-out | role-access-check remains a stub; qualified evidence assessment and Common provisioning handoff implemented, live access unverified |
| CAP-only / CAP-and-security choices | Separate response choices; optional current-revision security assessment and private Common handoff | No role grant or silent downgrade to CAP-only |
| Clean responses and templates | Business response omits internal IDs/codes/diagnostics; optional business-label CSV; instructions require public customer references | Model behavior needs conversational acceptance, not string-only test claims |
| Exact changes and readback | Existing create/update/read routes and approval/partial-outcome guards preserved | No new live acceptance run in this change |

## Requirement conflicts and dispositions

- Contributor lists are called mandatory in one rule but optional with warnings
  in later validation rules. The approved September25 decision permits
  contributor-free root creation with disclosed uncertainty and technical
  readiness; no extra user access attestation. Exact-artifact approval remains.
- The two empty-contributor access warnings cannot both be treated as universal.
  Verify visibility-specific target behavior before presenting one as fact.
- A named global owning team is not Everyone management. Preserve its ownership;
  recommend the default only for content explicitly broadly viewable/manageable.
- Example new shared profiles do not override the default-reuse rule. The user can
  explicitly choose new_profile; the choice is bound into the local change plan.
- Example countries, contributors and counts are illustrative, never defaults.
- Security assignment is requested in acceptance test6. The existing Common
  provisioning workflow is now the conditional handoff route. Automated existing-
  access verification remains a gap; use qualified supplied evidence and report
  blockers without affecting CAP-only/proposal/read work.
- Manage Administrator Profile Values was clarified as a typo for CAP.
  Preserve declared shared CAP routes; do not invent an unrelated API.
- No new certificate/default/lifecycle contract is inferred from other Catalog
  sections. The current CAP subsection and PM enhancements are the change scope.
- PM's200/400-character examples were explicitly invented. Preserve local bounds
  and validate real writes against current metadata; do not introduce those limits.

## Public functional reference

- [Public CAP documentation](https://docs.oracle.com/en/cloud/saas/talent-management/fatul/catalog-administration-profiles.html)

Use public documentation in customer responses; do not expose internal provenance.
