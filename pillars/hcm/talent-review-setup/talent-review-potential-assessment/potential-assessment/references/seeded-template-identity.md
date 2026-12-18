# Seeded Potential Rating template identity

## Selected read route

This resolver belongs only to Potential Assessment. It addresses the standard
seeded Potential Rating Questionnaire Template, which can appear in
questionnaireTemplatesV2 while the older questionnaireTemplates resource
returns zero records. It does not change Questionnaires or select a new write
route. The observed V2 representation comes from the user's exact target
response; validate it each run rather than treating the example as live data.

1. Resolve the current Talent Review subscriber and exact template selector
   through the declared lookups. Retrieve the complete selector row, including
   portable QstnrTemplateCode and returned join IDs if available.
2. Build the V2 collection URL from the selected environment's configured
   `restBaseUrl`, using the same standard resource-path format as
   `questionnaireTemplatesLOV`. Invoke `core.fusion-api.rest-api-client`:

   ```text
   GET /hcmRestApi/resources/11.13.18.05/questionnaireTemplatesV2
   REST-Framework-Version: 9
   fields=*
   finder=findByWord;Status=A,SubscriberCode=TR,SurveyType=
   limit=25
   offset=0
   ```

   Pass each query value separately using the client's `--query` option; let
   the client encode it. Do not request a collection URL, runtime revision,
   locale, or additional property from the user. Do not construct or switch
   to a runtime-revision route. The configured host and declared resource path
   determine the request URL.
3. Retrieve every page through that same standard collection path, advancing
   `offset` using returned pagination information and retaining `fields`,
   `finder` and `limit`. Require a collection response and validate its
   same-origin HTTPS `self` link identifying `/questionnaireTemplatesV2` as
   source evidence; a returned runtime link does not change the request path.
   Do not use `onlyData=true`, which removes the links needed for validation.
   Match the exact template Name locally; the finder filters active Talent
   Review templates, not a specific template name. Auth, transport, API failure,
   missing/invalid self link, or partial pagination blocks. A successful zero
   result is not authority for a default.

   If the declared collection route is unavailable or rejected, report the
   actual HTTP status and endpoint with the corresponding failure class.
   Stop before handoff for maintainer correction; do not ask QA for a URL,
   discover a runtime revision, try alternate routes, switch to
   `questionnairesV2`, or default template identity. No browser fallback is
   declared. The standard route must still be validated on the live target;
   the supplied runtime example alone is not proof that it is available.
4. Pass complete collection evidence to scripts/resolve_seeded_template.py.
   For paginated results, aggregate all rows only after every page succeeds;
   retain the page provenance and represent the complete collection with offset
   zero, count equal to all collected rows, and hasMore false. Do not manufacture
   complete coverage after a failed or missing page.

## Offline normalization

Run from the repository root (paths below are placeholders):

```text
python <potential-assessment>/scripts/resolve_seeded_template.py --selector <selector.json> --templates <v2.json> --subscribers <subscribers.json> --target <configured-HTTPS-origin> --checked-at <retrieval-time-with-timezone> --output <new-project-evidence.json> --dry-run
```

After a successful dry-run, omit --dry-run to persist to a new versioned path.
The helper never authenticates, calls Fusion, updates a template, writes a token,
or creates a DAT/import. It rejects overwrites and inconsistent evidence.

Require exactly one selector by exact fixed name and one V2 row by that same
name. Join V2 QuestionnaireCode to selector QstnrTemplateCode, never to a numeric
template ID. Require TR and the exact resolved canonical subscriber name,
Status A and SeededRow Y. Where the selector supplies technical join IDs, require
those to match too, using them only transiently. Require the V2 collection self
link to identify the configured HTTPS target and questionnaireTemplatesV2.
Do not persist opaque runtime URLs, ETags or generated IDs in normalized output.

## Existing Questionnaires handoff

Bind the normalized template_reference_evidence to the target, retrieval time,
run and immutable current source-evidence references in approved_business_specification.
Retain a verified target release when already available; otherwise use null
under the [release-label policy](release-label-policy.md), without prompting
the user for a release. The identity evidence contains portable
TemplateQstnrCode, template name, canonical SubscriberName, TR, Active and seeded
state. Questionnaires' local resolve_questionnaire_template already accepts
current approved target readback in task context. Use that input before its live
lookup; V2 normalization does not require changing its manifest, schema or code.

If an earlier questionnaireTemplates lookup returned zero, retain that result
as an older-resource diagnostic. The independently successful V2 resolution is
new evidence, not a fabricated success or an implicit validation waiver. Never
repeat the incompatible lookup solely because it was the previous default when
this exact current reference has already been supplied. If downstream rejects
identity for another reason, stop and return that precise blocker.

TemplateFormats and any explicit capability flags are observations, not a
numeric format mapping. Apply the separate scoped seeded capability default only
when appropriate, and resolve requested response-type pairs independently.
Review-point coverage is advisory under the task guidance and does not block
creation or handoff. Owner/category/reference validation, scored-answer field
validation, current live HDL schema, deterministic serialization and final
Data Loader approval remain required. Identity resolution alone never proves successful creation in Fusion.
