# Mandatory entry gate: all Learning Resources

The shared [Set-access recovery workflow](resource-set-filtering.md#required-no-access-workflow-for-all-three-resources)
is part of the initial Set-filtering check for all three resource types. When
filtering is enabled and a complete lookup returns no accessible Sets, stop
before template/proposal/load preparation and present privilege-gated Set
assignment or the separately approved Learning-profile deactivation handoff.
Preserve captured answers until fresh evidence resolves the blocker.

For Set applicability and choices across all three resource types, use the [shared two-profile Set contract](resource-set-filtering.md). This supersedes Learning-profile-only decisions below; the exact Learning-definition 404 exception remains.

Applies to fresh and resumed supplier, classroom and instructor setup, including
direct child entry. Preserve supplied business details; do not repeat intake.

Before requesting business fields or a populated workbook in a creation flow,
follow the Security-then-DFF pre-intake sequence in
[Intake and templates](intake-and-templates.md#first-response). Only environment,
resource type, login and blocker-remediation questions may precede those checks.
Preserve volunteered data. Defer only row-dependent person/location/value checks
until input exists, never identity, functional access or tenant DFF discovery.
The early gate accepts a resource composite's exact missing-person-only
diagnostics for instructor Person or supplied supplier/classroom Contact references
when login, privileges and resource access are verified and the row
visibility is still `missing` from source `none`. It returns `pendingPersonRowIds`
without changing the blocked composite or granting execution approval. Denied or
failed person lookups and all other access failures remain blocking. The full
foundation gate before proposal/loading still requires fresh `workersLov`
visibility for every instructor and every supplied supplier/classroom Contact; template delivery never satisfies that check.
An explicit standalone blank-template request may use the offline utility, but
that artifact never satisfies this gate or authorizes a creation-flow intake.

Apply [DFF input versus configuration](intake-and-templates.md#dff-input-versus-configuration):
discover first, request missing required values, offer supported optional values
once, and offer shared DFF setup once after discovery using that contract.
Collect field definitions only if accepted; declining continues normal setup.
Verified Redwood profile disablement is advisory, not a creation blocker;
carry its visibility notice through both prerequisite gates.

1. Reuse valid login or request login, never a typed operator username. Collect
   current verified functional access, assigned-role evidence, page enablement,
   Set applicability and existing resource DFF configuration. Display both required
   privileges and the role supplying them, and explain Set/DFF results.
   Display the page-profile decision message, including the exact profile option,
   verified value and applicable level, following the foundation assessment's
   customer-facing wording. Enabled is an informational confirmation, not an
   advisory; unknown is never reported as disabled or enabled.
2. Run the early prerequisite gate through the template CLI. Use the existing
   foundation context/assessment schema and provider evidence, with provisional
   row IDs if business input is not yet known. Row-specific location/person/value
   validation can remain unresolved here and is mandatory later. Configuration
   discovery must precede reference searches; do not confuse absent input with
   absent DFF configuration. No new setup writes are authorized.
3. Always generate and link the resource-specific Excel template, even when all
   values arrived in chat or a file. Include all supported fields and all evidenced
   applicable Set/DFF inputs; mark required columns and explain classifications.
   Do not ask the user to re-enter supplied values. Record delivery before searches,
   dependency handoffs or proposal preparation.
4. Before advancing, run prerequisite_gate.py with --context, --assessment,
   --evidence-root, --resource (canonical resource name), and --delivery.
   The delivery JSON carries schemaVersion, runId, target, requestFingerprint,
   resourceType, contextFingerprint, assessmentFingerprint, presented=true,
   messageRef (actual message/link reference), presentedAt, and evidenceRefs with
   the generated XLSX relative path and SHA256. Use current context/assessment
   fingerprints from foundation_assessment.fingerprint. Do not fabricate delivery.
5. Run the complete foundation gate again before proposal/loader handoff, then
   run prerequisite_gate.py again with the template-delivery receipt for every
   resource type. A missing delivery receipt blocks all supplier, classroom and
   instructor creation proposals and loader handoffs.
   preserve the existing exact-artifact approval. Early passage never authorizes
   creation. Changed request, environment, login principal, configuration or
   resource invalidates evidence; recollect and regenerate as necessary.

Tenant-validated `generate-template` still requires --context, --assessment and
--evidence-root. Gate observations expire after one hour in addition to the
current-run cutoff. Unknown, missing or stale checks block; no automatic bypass.
An existing local scope-exception route must not be relabelled as verified access:
this initial gate does not accept bypass evidence and reports a blocker instead.

Use only declared read-only providers to obtain example references after the early
gate. Sample generation is the sole reference-discovery exception before template
delivery; it never authorizes creation or dependency setup. Fictional classroom/
supplier names and descriptions may be combined with accessible, verified location,
person or supplier reference labels. Do not invent people, copy private employee
attributes, or treat a sample as a selected reference. Keep samples on the separate
Examples - DO NOT UPLOAD sheet; parsing must ignore that sheet. If references are
unavailable, leave those example cells blank and disclose the gap.

Pass verified examples to the template CLI using --sample-references with a JSON
object containing schemaVersion, runId, target, requestFingerprint, resourceType,
observedAt, evidenceRefs (provider-output path/hash), and values (supported reference
keys to display labels). Resolve each label uniquely through the declared provider
before writing this evidence. This local check verifies binding/integrity, not the
truth of a provider observation. The default example sheet uses synthetic names,
description and capacity only; absent reference evidence leaves reference cells blank.

This is local evidence validation, not a security boundary around the shared REST
client. Operators must use these entry points; direct shared client calls cannot
be intercepted without changing core. No shared/core changes are authorized here.
