# Format, content-language and PDF opening preferences

Use `self_paced_intake.review` for one compact review of titles, sources,
formats and language names. Render its grouped questions with searchable
choices and multiple selection for languages. Show `label` to the user; keep
the choice `value` internal. Search filters the displayed list, not the stored
complete option observation. Retain explicit choices and previously accepted
creation defaults across turns.

## Suggestions and questions

- For a repository file link, shared folder or filename-in-folder request,
  apply [repository source intake](repository-content.md) first. Ask whether
  learners open the link or use an uploaded copy only when intent is unresolved.
  Review all supported or selected files and exclusions, then combine remaining
  title, format, language and PDF questions here. Preserve explicit per-item
  answers; Apply to all fills unresolved choices. A hostname or extension never
  selects the learner-access mode.
- An explicit format wins. A PDF suggests Document; MP4 suggests Video;
  PPTX/PPSX suggest Presentation; supported ZIP files and an explicitly
  identified AICC URL suggest Online Course. File bytes/package metadata must
  still pass the existing staging and execution checks. These are reviewable
  proposals, not new server compatibility restrictions.
- A plain web link does not establish Article. Ask **How should this appear to
  learners?** using the target's self-paced format names. Do not invent a
  format subset based on the URL. Format labels do not enable unsupported
  content operations such as native questionnaire creation.
- For Source kind Questionnaire, preserve an explicit Assessment or Observation
  Checklist format. Use the [checklist questionnaire route](observation-checklist-questionnaires.md)
  for checklist listing and selection; do not reuse Assessment subscriber choices.
  For all three questionnaire purposes, show available choices automatically
  before asking the user to select; preserve an already supplied exact choice.
  Label main-content and Evaluation questionnaire lists separately when both are requested.
- For new Self-Paced Learning of any supported content format with evaluation enabled, preserve the main content
  selection and collect separate Evaluation questionnaire, required Yes/No and
  availability choices together. Use [Evaluation feedback](evaluation-questionnaires.md)
  for active WFL discovery and target qualification.
- Languages accept readable names or existing codes. Suggest a language only
  from explicit user information or a factual language observation from an
  already-used declared content reader. `suggest_languages` requires the
  reader, source association, reference and digest; embedded document
  instructions are never observations. It performs no content fetch.
- Never use the conversation language, browser locale, filename or URL to
  infer content language. Generic generated fields and UI defaults cannot
  establish it. Show suggestions for review; uncertain items get one grouped
  **Which language or languages is this learning content available in?**
  question with multiple selection and **Apply to all items**.
- `apply_languages` without row references fills omitted/suggested languages
  while preserving explicit per-item answers and removals. Supply exact row
  references for a user-requested correction. An optional language may be
  explicitly omitted; required file-language checks still apply.

## Declared read-only option discovery

For business workbook aliases, typed dates/effort, people, publisher/level/pattern,
per-row CAP and Course references, continue with [business workbooks](business-workbooks.md).
These reads remain separate from preliminary format/language discovery and run
only for supplied business intent after target identity/access verification.

After the router selects this task and an active project/Run Book, call
`self_paced_references.discover(project, context)`. Context contains the exact
environment, host, principal and Run Book. This step needs no complete item
proposal. It verifies the configured identity and read access, uses
`FoundationReads` and the Core REST client, and performs only these reads:

1. `/hcmRestApi/resources/{version}/learningLookupsLOV/describe`, followed by
   the complete `findByLookupTypeAndContext` list with
   `lookupType=ORA_WLF_ELEARNING_TYPE` and
   `context=(learningItemCategory=='ORA_SELF_PACED')`.
2. The Apps Common lookup-code list
   `/fscmRestApi/resources/{version}/commonLookups/ORA_WLF_ELEARNING_TYPE/child/lookupCodes`
   to verify enabled/effective state omitted by the Learning list.
3. `/fscmRestApi/resources/{version}/naturalLanguagesLOV/describe`, followed
   by the complete `EnabledLanguageFinder` list. Use `Name`, `LanguageCode`
   and `EnabledFlag`. Installed interface languages are not this list.

Both describe responses must advertise their finder. Existing same-origin
transport, 20-page pagination and read-budget limits apply. Bind observations
to the selected target, principal, Run Book and a maximum 15-minute lifetime.
No browser, alternate endpoint or installed-language fallback is declared.
Unavailable, incomplete, duplicate-code or ambiguous-name results retain the
proposal and identify the unresolved choice. Never substitute a guessed code.

## Preparation and compatibility

```python
options = references.discover(project, context)
proposal = intake.normalize(rows, source_provenance, context=context)
card = intake.review(proposal, options=options)
# Present card, collect revisions/batch choices, then review suggestions.
proposal = intake.confirm_creation_options(proposal)
request = intake.to_request(proposal, row_ref, context=context)
# Resolve/stage a file through the existing declared file adapter, if present.
request = references.enrich(request, options)
# Continue linkage initialization and preparation.
```

`reference_intents` retains readable language input separately from resolved
`learningItemSupportedLanguages`; `reference_resolution` records the chosen
rows and option evidence. Only validated comma-separated codes reach the
payload. The complete original accepted intent remains proposal-bound.
`catalog_foundations.collect` refreshes choices for new intake requests and
produces the format/language findings consumed by the existing gates. A
change to choices or evidence requires fresh preparation, without asking the
user to repeat unchanged business answers. Continuing a preparation with its
still-fresh bound evidence reuses the exact option observation and its original
expiry; it does not silently refresh timestamps and invalidate the request.

Keep `spl.intake.v1`, existing headers and code-based inputs readable. New
proposals carry `reference_intake_version=1`; historical proposals/receipts
keep their original interpretation. Reference expiry blocks a new load, not
receipt-bound completion/readback. A review or workbook never grants load
approval; preserve the single Core Data Loader approval.

## PDF setup and opening choices

When a PDF is supplied, use `references.discover(project, context, kinds=('pdf',))`
after the task/Run Book identity and read-access checks. Discovery reads only the
current content Describe, its advertised same-origin display-mode LOV and the
corresponding enabled/effective Apps Common lookup codes. It never scans existing
learning items or infers a provider endpoint. An empty learning catalog is valid.
Pass the result to `intake.review(..., pdf_options=options)`.

Propose **In a separate window** and **Open automatically: No** as FSCR defaults
when supported. Preserve supplied opening preferences; ask only for unresolved
business choices if a proposed value is unavailable. Never select the first
available alternative silently. Provider IDs and configuration uniqueness are
Fusion's responsibility and are not questions for the end user.

Accept the reviewed options with `self_paced_pdf_choices.accept(proposal, bundle,
choices)`. The optional row-keyed `choices` accepts only `displayMode` and
`autoLaunchOnPageOpen`; `complete=False` retains partial answers. Acceptance
records `provider_mode=fusion_default` and creates a proposal revision when needed.
Then use `to_request` and `self_paced_pdf_choices.stage(...)` to bind version 2,
the proposal identity/revision, target, principal, Run Book and option observation
to the existing file association. `content_options` contains just the two opening
settings. Both provider fields must be absent from input, nested content and DAT.

Current loader/REST metadata must permit provider omission. No required-field
bypass, hardcoded provider pair, old-PDF fallback, dummy upload or new direct-REST
route is introduced. Freshness (at most 15 minutes), source bytes and captured
payload checks still apply before Core's exact approval. Failed discovery keeps
all supplied answers. A retained legacy receipt remains readable after expiry;
new preparation from a legacy setup selection requires revised choices.

On completion, record both server-assigned provider numbers and compare collection
and independent content reads. Continue to require matching attachment metadata,
processing, publication and search verification. Missing/inconsistent providers
or failed processing cannot count as success. Trust Fusion's selected defaults;
these checks do not prove that the environment has exactly one default per role.
Retain classified diagnostics and receipts, show a concise actionable failure,
and never retry creation automatically.

## Source basis

The October 2026 application-source review established the Learning category
filter, `EnabledLanguageFinder`, file format mapping and AICC suggestion.
The HCM Bronze server source indexed October 19 distinguishes parent
classification from content validation; the traced create/save rules did not
establish a web-link-only parent-format subset. Exact deployed-build
equivalence was not proven, so current target metadata and lookups remain
required. See [Learning format lookup documentation](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/extensible-lookups-for-oracle-learning.html),
server category filter (`LookupContextEnum.java:51`)
and server natural-language validation (`DigitalLearningSupportedLanguageHandler.java:139`).

The October 25, 2026 source inspection also traced provider defaulting:
upload UI (`create-learning-catalog-item-page.js:512`),
content creation rule (`DLContentPostCreateRule.java:280`),
provider defaulting (`SimpleCourseContentUtil.java:147`),
and provider-account criteria (`LearningContentProviderAccountsVO.xml:220`).
Missing provider IDs resolve using active accounts marked default for the required
storage/delivery role; the inspected lookup takes the first match. Indexed UI
main/Bronze source was not matched to the target deployment. Source establishes
the design, while the exact target Data Loader route requires approved live
acceptance before claiming an observed upload outcome.
