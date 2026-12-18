# Benefits Eligibility Profile Handoff

Use this contract only for a requested eligibility profile dependency. Follow
the same ownership pattern as Performance Management Check-In Templates:
Benefits owns profile creation; the consumer owns association and readback.
Opportunity Marketplace and Employee Communications likewise reuse the Benefits
provider rather than implementing their own profile generator.

## Provider and inputs

Read [Benefits Eligibility Profiles](../../../benefits-configuration/benefits-eligibility/eligibility-profiles/SKILL.md)
(`hcm.benefits-configuration.benefits-eligibility.eligibility-profiles`) before
delegating. Preserve the selected project and environment, exact requested
profile name, workforce population, inclusion/exclusion criteria, effective
context, profile type, supported product usage, and assignment scope. Collect
only missing provider-required inputs. Do not infer eligibility policy from an
Absence plan name or broaden the requested population.

Use the provider's supported intake. For its workbook route, pass the exact
user-supplied workbook unchanged. If missing, offer its sample workbook and
completion guide and wait for the user's completed file. A bundled sample,
another module's workbook, or a prior run is not the user's import source.
Do not copy the Communicate/Marketplace product-specific adapters or usage
codes into Absence. The provider's supported product list does not define an
Absence usage code: validate the user's selected supported usage through that
provider and the consumer lookup. Never invent ANC or ABS, silently choose
BNFT or GLOBAL, or substitute a different assignment scope to pass validation.

## Conditional creation

1. A profile-only creation request routes directly to the provider; it needs
   no Absence plan/type/certification/agreement selector or source archive.
2. For association with an existing profile, use the consumer's current exact
   lookup. No provider creation workflow or workbook is required.
3. Explicit create-if-missing intent first uses that lookup. Reuse one compatible
   exact result; create only after a successful, fully paginated lookup proves
   no match. Ambiguity, authorization failure, or transport failure is not
   evidence of absence. For explicit new-profile intent, honor the provider's
   duplicate checks and never silently modify an existing profile.
4. Delegate authorized creation to the provider's supported Plan Copy workflow,
   retaining its prerequisites, validation, preview, approval, monitoring, and
   recovery. An association request or missing reference alone does not
   authorize profile creation. Do not place profile definitions in an Absence
   DAT, call a direct creation API, or submit its ZIP as an Absence object.
5. Require successful provider completion and fresh target-bound profile
   readback. A generated package, preview, submitted job, or accepted request
   does not prove creation. On provider failure, timeout, unsupported criteria,
   or incompatible usage, stop association and report the provider's blocker
   and recovery path. Do not retry a submitted import or switch execution routes.

## Resume and verify the association

Retain the original consumer request and provider result reference. After
verified provider completion, automatically resume the consuming task from its
registry start node so current readiness, identity, metadata, and effective-date
checks run again. The original create-and-attach request supplies continuation
intent; do not require a second handoff request or replay completed creation.

| Consumer | Fresh exact resolver | Association value |
| --- | --- | --- |
| Absence Plans | `resolve_absence_plan_eligibility_profile` | Returned `EligyPrflId` as `BenefitsEligibilityProfileId` on the requested `eligibilityProfiles` child |
| Absence Types | `resolve_eligibility_profile` | Returned `EligyPrflId` as `EligibilityProfileId` |
| Absence Certifications | `resolve_absence_certification_eligibility_profile` | Returned `EligyPrflId` as `EligibilityProfileId` |
| Leave Agreements | `resolve_agreement_eligibility_profile` | Returned `EligyPrflId` as `EligibilityProfileId`, only for the Profile eligibility rule |

Require the resolver's existing pagination, exact name/ID consistency, and
operation-specific compatibility checks. Retain supplied association sequence,
dates, and other required values; ask only for missing applicable values.
Do not copy another module's consumer filters or relax an existing resolver.
Identity-only maintenance does not acquire a new profile requirement.

Prepare the association through the consumer's existing Data Loader workflow,
with its own source verification, immutable preview, approval, and saved-record
readback. Profile creation and association are separate operations and approvals;
honor each owner's approval workflow without adding a duplicate approval gate.
Report profile creation and association outcomes separately. Claim the compound
request complete only after verifying the saved consumer attachment; retain a
verified created profile if the later association fails, without deleting it or
recreating it automatically.
