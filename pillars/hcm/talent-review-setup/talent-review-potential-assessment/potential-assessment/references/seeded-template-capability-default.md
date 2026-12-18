# Seeded Potential Rating template capability default

## Scope and authority

This is a developer-approved Potential Assessment product default: the standard
seeded `Potential Rating Questionnaire Template` for subscriber code `TR`
supports all template response formats. Its source is the user's explicit
repository change request; it is not an Oracle REST readback or a universal
Questionnaires default. The Questionnaires skill remains unchanged.

Apply only after resolving exactly one current target template with the exact
name, canonical Talent Review subscriber, active status, portable template code,
and seeded identity from approved target evidence. Never hardcode template ID 50,
questionnaire ID/code 100, a response-type ID, or TemplateFormats numbers. Missing
or ambiguous identity, nonseeded/custom templates, another subscriber, inactive
status, and explicit incompatible target capability evidence do not qualify.

## Resolution and precedence

1. Resolve identity through the task-owned
   [seeded-template identity resolver](seeded-template-identity.md), retain its
   current readback evidence, and supply it to the existing Questionnaires local
   template check. Preserve a previous empty older-resource result separately;
   the independent V2 identity readback satisfies identity, not this default.
   Missing or mismatched V2 identity remains a blocker.
2. Resolve every requested QuestionType and ResponseTypeName pair through the
   Questionnaires workflow's declared current-target response-type lookup. The
   default does not populate `validation_evidence.response_type_pairs` without
   that independent exact lookup.
3. Prefer explicit current target capability evidence when available. If it
   contradicts the requested format, block and disclose the conflict. An omitted
   flag alone is not evidence that this seeded template disallows the format.
4. For omitted capability evidence only, use the scoped default: all formats
   registered in the target response-type catalog are allowed by this template.
   Bind the default only to the requested resolved pairs. Do not invent format
   labels, map TemplateFormats numbers, or infer a numeric identifier from a name.
5. Pass the template-bound context below in `approved_business_specification`.
   The invoking agent retains this source distinction while applying the
   existing Questionnaires template-capability check. Do not change the generic
   skill, generate a separate DAT, or put these context fields into HDL rows.

## Handoff context

`template_capability_context` is an authored Potential Assessment context block
inside the existing business-specification input, not a new executable API or
Questionnaires schema field. Bind it to the current target and run. Record:

- resolved template name, portable template code, canonical subscriber name,
  subscriber code TR, active/seeded identity, and identity evidence reference;
- `source_kind: product_default` and this policy reference;
- `default: all_target_registered_response_formats`;
- requested exact target-resolved QuestionType/ResponseTypeName pairs with their
  independent response-type evidence references;
- `capability_lookup_status: unavailable` when the flag was omitted, preserving
  the original diagnostic/evidence reference rather than claiming a passed GET;
- `conflicting_target_evidence: false` only after inspecting the available
  current evidence, plus the run identifier and target binding.

This supplies the missing allowed-format context only. Do not ask the user for
radio-button screenshots solely because this qualifying template omits a flag.
If Questionnaires cannot accept that context, return its precise blocker. Do not
silently invoke its run-scoped validation-waiver mechanism or claim successful
live verification; any such exception still requires that workflow's explicit
run-scoped authorization.

## Preserved checks

The default does not authorize every question feature. Current target HDL
registration, Question/Answer MERGE support, exact columns and parent keys,
category, owner, response-type pairs, question/answer identifiers, comments and
mandatory choices, scored-answer fields, duplicate/lifecycle checks, deterministic
serialization, and Core Data Loader validation and approval remain required.
Potential Assessment rating-model prerequisites remain required. Review-point coverage is advisory under the task guidance and does not block creation or handoff.
The default grants no live operation, template edit, meeting association, retry,
scoring change, or claim of successful creation.
