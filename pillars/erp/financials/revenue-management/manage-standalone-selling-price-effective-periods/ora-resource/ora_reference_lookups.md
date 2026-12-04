# Effective period reference lookups

Source: [evidence and limitations](../references/evidence.md). Internal PVO/SQL is evidence, not a supported runtime client. Read-only calls require the active routed workflow and its privilege checks.

## Local Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_ssp_eff_prd_flex_configuration | Explicit DFF value or context change | Operation values and exact-key fresh baseline | Assisted comparison under Task Hook; no live request | AttributeCategory and Attribute fields | Compare explicit values to baseline; unchanged values require no lookup; changed values stop pending verified configuration | No inferred values; preserve baseline | Return DFF_CONFIGURATION_UNVERIFIED for affected operation |
| verify_ssp_eff_prd_translation_language | Translation creation or explicit provenance change | Operation entity keys, values and exact-key fresh baseline | Assisted comparison under Task Hook; no live request | Language and SourceLang | Translation creates and changed provenance stop pending verified creation/update rules; unchanged provenance requires no lookup | No inferred Language or SourceLang | Return TRANSLATION_RULES_UNVERIFIED for affected operation |

The lookup node always evaluates applicability. Its contract is complete even when an applicable operation returns a blocked result. A ready registry establishes executable validation, not satisfied business prerequisites. No readiness override is needed for operations with no applicable lookup. Evaluate these conditions against the proposed final values and fresh baseline during Task Hook validation. The parent-period validator also blocks changed DFF values; it does not validate translation rows. Do not treat a no-change assertion or registry readiness as proof of preservation. Any explicit task-rule waiver follows the existing Task Hook contract and remains visible; it does not establish product support.

## What these resolvers mean

A resolver is a named validation/lookup responsibility referenced by these resource tables. These names identify assisted local validation responsibilities, not Oracle APIs or database procedures. Automatic live configuration retrieval is not implemented; applicable changes fail closed with a specific issue.

### resolve_ssp_eff_prd_flex_configuration

When DFF values are supplied or AttributeCategory changes, identify the selected enabled context, map each requested business segment to its CSV attribute, and check its value set, requiredness and default rules. Return the validated context/segment mapping and evidence, or a specific validation issue. Do not replace a configured segment limit with the physical column limit.

Use target-bound evidence to map each segment to its CSV attribute and configured limits. Physical storage size alone is not a complete deployed-segment validator.

### verify_ssp_eff_prd_translation_language

When creating a translation or changing language/provenance, check that Language is an enabled language code and establish how SourceLang must be supplied or preserved. Return verified codes and provenance handling with evidence, or identify the missing rule. SourceLang records the source language of the translated text; it is not automatically equal to Language.

Preserve existing provenance for unchanged translations. Verify allowed codes and creation/update rules for the selected environment before enabling changes. Missing retrieval does not block unrelated operations; applicable changes remain blocked until validation is implemented.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SSP_EFF_PRD.LOOKUPS | step | 20 | evaluate_result | success->SSP_EFF_PRD.DEPENDENCIES;failure->SSP_EFF_PRD.RETURN_ISSUES | SSP_EFF_PRD.INPUT | stop | always |
