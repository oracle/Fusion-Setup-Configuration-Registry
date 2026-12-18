# Recommendation business intake

Assess business intent locally before resolving target references or preparing a
load. Supported creation is released through Core Data Loader. The normalized assessment format
below is not a Fusion payload or an enabled execution route. For linked XLSX
input, use the [bulk workbook contract](bulk-workbook.md).

## Required information and defaults

| Class | Treatment |
|---|---|
| C1 | Required user information; keep missing values unresolved. |
| C2 | Suggested values need user acceptance before entering the proposal. |
| C3 | Use a proven applicable default without asking for each field; retain its basis. |
| C4 | Omit absent optional information. |

Require a local profile key, name, type, attribution, processing rule, selections
and explicit audience. Specific resources also require a category. Do not assume
Self attribution or Recurring processing without applicable context. The bounded
administrator default qualification below can supply Recurring. Start Date defaults to the supplied
current operation date in the stated environment timezone; recompute at execution.
Only current/future date-only values are allowed. Stop Date is optional and must
be on/after Start Date. Recurring without an end does not create a schedule.

Omit absent Summary, Comments, Priority, Notes and Stop Date. Explicit null, zero
or false are not omission. Keep Notes to Recipients separate from Comments until
their distinct mapping is confirmed. Do not request generated IDs, numbers or
statuses as creation input. A local profile key only links input rows.

Audience Reference and specific-resource Reference accept business names as well
as existing numbers/IDs. Apply [name resolution](name-resolution.md) across
conversational and tabular intake before asking the user for technical identifiers.
Preserve the name in business input; map only the independently verified owner ID.

## Profile and audience combinations

| Type | Selections | Audience boundary |
|---|---|---|
| `specific` | One or more existing Learning Items or Career Roles; category must match | Person, person number/email lists, filtered workers, analysis, organization, user group, directs, job, position |
| `resources` | One or more resource recommenders AND resource types | Filtered workers, analysis, organization, user group, directs, job, position; no person/person lists |
| `objectives` | Objective and/or work-system recommenders; no manual resources | User group; Job for career-role recommendations; Directs for Skills similar to skills on talent profile only. Other combinations require separate qualification |

Automatic resource types are Learning Items, Learning Topics, Journeys and
Official Communities. All actual combinations, features, skills prerequisites,
lookup values and security-filtered references require the owning provider's
confirmation. A known label does not prove a deployed capability.

For automatic resources, preserve six independent controls: uncurated role
skills, uncurated resource skills, curated outcomes, required role skills, resource
catalog search and skill synonyms. Blank means resolve the applicable default;
explicit No must be preserved. Uncurated role skills, uncurated resource skills
and required role skills apply only to Current role gaps and Career of interest
gaps. Curated outcomes, catalog search and synonyms also apply to Skills being
developed and Manager-assigned skills. Mixed popular/trending
selections do not inherit those controls. Resource-specific restrictions and
feature-dependent defaults remain unresolved until the service verifies them.

## Matching questions in conversational intake

Use `recommendation_intake_review.review` (or its `--dry-run` CLI) and its
`matchingReview` output to select matching questions. Each entry has `key`,
`input`, `appliesTo`, `defaultResolutionRequired`, and `question`. Entries come
only from the freshly assessed applicable controls. Explicit Yes/No has no
question; omitted/blank values have candidate wording for default resolution.
An entry is not proof that a tenant default is unavailable: first use the selected
workflow to qualify the applicable default. Ask its question only if that default
cannot be qualified. Identify its `appliesTo` recommenders in mixed profiles.
Never create extra questions from Describe attributes or a generic six-field list.

Resolve existing correction/intent questions first: invalid intake returns an
empty `matchingReview`. Re-run review after corrected input, an audience identity
resolution, a changed recommender, or resumed intake; do not reuse a previous
question list. The existing review status describes structural input only and
never grants live readiness. Default evidence and exact mapping remain required.

## Normalized local assessment

```json
{
  "operation": "create",
  "context": {"operationDate": "2026-11-02", "timeZone": "Asia/Kolkata"},
  "profiles": [{
    "profileKey": "SYNTHETIC_P1",
    "include": "Yes",
    "name": "Synthetic learning recommendation",
    "type": "specific",
    "category": "Learning recommendations",
    "recommendAs": "Administrator",
    "processingRule": "One time",
    "selections": [{
      "kind": "Specific resource",
      "resourceType": "Learning Items",
      "reference": "Synthetic course reference"
    }],
    "audiences": [{"method": "User group", "reference": "Synthetic group reference"}]
  }]
}
```

These values are synthetic labels, not validated tenant values. Supply the actual
operation date and timezone. From the task folder:

```sh
python3 scripts/recommendation_intake.py --input private-input.json --dry-run
```

Only explicit Include Yes selects a profile; blank/No excludes it and its children.
The assessment keeps each profile atomic, blocks duplicate selected parent keys,
collapses identical child rows with source positions and retains field errors.
Unknown meaningful fields are surfaced rather than silently dropped. Failed
profiles do not erase the assessment of valid siblings. It does not form a cross
product between separate profiles.

Applicable defaults may be supplied under `defaults[profileKey][field]` with
`value`, `applicable: true` and a nonblank `basis`. These assertions remain
`supplied_not_live_verified`. Missing or unproven required defaults block the unit.
The output includes a fingerprint, effective values and remaining reference
checks. `local_ready` is only structural readiness; `liveReady` is always false.
Keep person-bearing inputs and assessment output outside tracked source files.

## Administrator creation defaults

The creation contract has conditional defaults. When the request explicitly uses
`dataSecurityPrivilege=ORA_ADMIN`, omitted Processing Rule defaults to
`ORA_WLF_RECOM_PRULE_RECURRING`. Omitted Priority defaults to
`ORA_WLF_RECOM_PRIORITY_DEFAULT`. Recommend As has no established creation
default and remains required. The current user's recommender identity is a
different field and must not be used to infer attribution.

The bounded mapper explicitly supplies `ORA_ADMIN`. Do not infer this context
from the signed-in user's role: omitting the request privilege selects manager
context in the creation contract, which has different processing behavior.
Preserve an explicit One time or Recurring choice. A recurring profile does not
authorize this skill to create an ESS schedule.

`scripts/recommendation_defaults.py` qualifies these two defaults locally using
lookup responses already obtained through the selected Core validation route.
It does not make those reads or enable a new route. Call
`qualify(request, target, evidence, now=...)` before conversational review, or run
the script with `--input <private-input.json> --dry-run`, supplying these four
fields in that JSON. `target` contains exact `environment` and `principal`.
Evidence contains exactly:

- `target`, matching the selected target and principal;
- `requestFingerprint`, the existing intake `digest(request)`;
- timezone-aware `observedAt` and a nonblank Core reader `sourceReference`;
- `dataSecurityPrivilege`, explicitly `ORA_ADMIN`;
- `lookups.processingRule` and `lookups.priority`, each with `lookupType` and
  complete `pages`. Every page has `offset`, `count`, `hasMore` and `items`;
  normalize each item to `LookupCode` and `Meaning` only.

Use lookup types `ORA_WLF_RECOM_PROCESS_RULE` and `ORA_WLF_RECOM_PRIORITY`.
The helper requires complete, unambiguous codes, matching target/input and reads
within five minutes of the supplied check time. Missing codes, conflicting
default assertions and unmapped processing labels block qualification. These
are evidence consistency checks; the helper does not authenticate supplied data.

Pass the returned `request` into local review with the same target. Preserve the
qualification record and its evidence fingerprint. Only absent/blank fields get
defaults; explicit values, including invalid null/false/zero, are not replaced.
Other optional fields stay omitted. Qualified Priority is disclosed as C3;
without applicable evidence it may remain omitted as C4. No C2 confirmation is
added for these defaults.

The result is `source_contract_lookup_supported`, with `liveBehaviorVerified`
false. The source contract establishes the default rule, while lookup evidence
only establishes that its code is available in the supplied target snapshot.
Neither proves deployed source parity or a successful omission-based create.
Intake retains `supplied_not_live_verified` and a source/evidence basis. Requalify
current evidence in a supported execution route before preparing a live preview.
Do not claim that a synthetic review is actual user acceptance.

## Markdown and literal text

Apply these rules when the assistant interprets conversational prose, before
writing the normalized request or attempting name discovery. They apply to Name,
Summary and Recommendation Comments together, including maintenance requests.
For an ordered labeled Name/Summary/Recommendation Comments block, use
`scripts/recommendation_text_intake.py` on the exact received text before deciding
whether clarification is necessary. It handles the bounded source forms below;
it is not a general natural-language or HTML parser. The normalized intake still
receives interpreted values. Review can now check those values against the raw
source through `textSource`, rather than trusting nonblank fields alone.

- In ordinary Markdown prose, a backslash immediately before a line ending is a
  hard-break marker, not a trailing character in the preceding field. A
  Markdown escape before punctuation, such as `\<Beginner>`, displays as
  `<Beginner>`. Remove only the presentation syntax in that context. Two spaces
  used for a Markdown hard break are presentation too. A line ending that
  separates labeled fields does not become part of either field value.
- Inline code, fenced code, explicitly quoted literal values, and text the user
  explicitly says is literal retain their characters. In particular, an intended
  trailing `\`, `C:\Learning\`, or literal `\<Beginner>` must not be stripped.
  Do not apply a global backslash replacement, Python/JSON escape decoding,
  whitespace trimming, Unicode normalization, or HTML entity decoding to business
  text. Preserve accents, multilingual text, apostrophes, ampersands and angle
  brackets exactly. Do not interpret markup inside an explicitly literal value.
- Workbook cells, CSV cells and parsed JSON fields are structured values, not
  conversational Markdown. Preserve their text after the owning format parser
  has read it; do not unescape it again. These rules do not relax existing field,
  delimiter, length, query or loader restrictions.
- Repeated backslashes alone do not establish conflicting literal intent. A
  copied whole-message hard-break presentation has three backslashes at the
  Name and Summary line ends, hard-break markers on the surrounding non-field
  introduction/instruction lines, and backslash-only paragraph separators.
  When all those markers are present in ordinary prose, the local helper removes
  that outer presentation layer once, then applies the ordinary Markdown rules
  above. Continue with its displayed values without a formatting confirmation.
  Explicit literal directives, code fences, inline code and quoted values take
  precedence and disable that copied-presentation rule. A run of three slashes
  without that whole-message pattern retains its ordinary Markdown literal
  meaning; never remove arbitrary repeated slashes until none remain.
- If explicit formatting and literal instructions conflict or the remaining
  context supplies genuinely competing interpretations, retain the
  original request and ask one focused question showing the affected value and
  the alternatives in code formatting. Hold the affected field unresolved;
  continue independent local work, but do not construct a ready request, query
  with a guessed value, or ask the user to rename it to bypass the ambiguity.

Run the helper with `--input <private-source.txt> --dry-run` (UTF-8, default
`--format markdown`). `local_text_ready` supplies exact `fields`, a source
fingerprint and `clarificationRequired: false`; it does not establish live
readiness. `needs_clarification` identifies a recognized explicit conflict.
`needs_interpretation` means the bounded layout is unsupported (for example
unlabelled prose, duplicate labels or multiline field values); continue ordinary
intake interpretation without silently dropping text. Do not equate an unsupported
layout with ambiguous user intent. Never invent or truncate a raw source to make
this helper succeed. `--format literal` preserves labeled literal values;
`--format structured` reads an already parsed JSON field object without unescaping
its values again. Workbook and CSV parsers remain unchanged.

Show the interpreted Name, Summary and Recommendation Comments together in the
normal conversational review before discovery or preparation. Use literal-safe
display (for example code spans, or a fenced block when needed) so a trailing
backslash or `<Beginner>` is visible. Disclose absent optional text as omitted.
For unambiguous presentation syntax, continue with these displayed values through
the normal review; do not add another confirmation or load-approval gate. An
uncertain interpretation is a question, not accepted C2 intent.

For example, in ordinary Markdown prose these synthetic lines:

```text
Name: LRTEST Global Learning 1120K – Café\
Summary: Développer ses compétences — सीखना — 学习\
Recommendation Comments: Learn & grow: O'Brien's guide \<Beginner> — धन्यवाद — 谢谢
```

represent Name `LRTEST Global Learning 1120K – Café`, Summary
`Développer ses compétences — सीखना — 学习` and Recommendation Comments
`Learn & grow: O'Brien's guide <Beginner> — धन्यवाद — 谢谢`. The outer fence above
only exposes the example's source syntax; the request being illustrated is prose.
If the user actually supplies these lines as a literal code block, retain its
literal values instead.

A correction requires a revised normalized request, incremented review version
and fresh review fingerprint. Discard affected mappings, name-query/collision
evidence and prepared previews and requalify through the selected route; never
reuse approval for the previous values. Preserve the original draft as history.
An actual backslash in a profile title still encounters the existing unqualified
query-escaping restriction. Report that distinct capability gap after establishing
literal intent; do not weaken the guard or silently change the intended title.

## Conversational review

First apply [Markdown and literal text](#markdown-and-literal-text). For one
conversational profile, the assistant retains the user's original intent
and normalizes it into the assessment format. The assistant interprets prose;
`recommendation_intake_review.py` checks that interpretation and its review state,
not natural-language understanding. Give it exactly `intent`, `target` (environment
and principal), positive integer `version`, `request` (the assessment object), and
`suggestions` (field keys with `value` and a nonblank `basis`). For a source form
handled by the text helper, also give `textSource` with exactly `format` and
`value`: for conversational Markdown, `format` is `markdown` and `value` is the
original received message, including line endings and backslashes. The review
rejects unsupported/unresolved text or any mismatch between its interpretation
and the normalized Name/Summary/Comments. Source changes invalidate the review
fingerprint. Existing normalized callers without `textSource` keep their current
contract; their output alone does not prove source interpretation. Keep this
input private.

Start with the user's supplied values and an explicit local profile key/Include
Yes. If type or audience is missing, ask those minimum questions first; retain
the other findings for the next turn. Never infer all workers. A proposed name,
type, category, selection or audience interpretation is C2 and appears separately
with its explanation. Suggestions cannot replace explicit values or nulls. Never
invent attribution, processing defaults, optional text, resources or recipients.

Run `python3 scripts/recommendation_intake_review.py --input private-review.json
--dry-run` to display the local review. The full normalized assessment remains
visible so the user can correct any interpretation. An exit code of zero can
still mean suggestions await review; it is never execution approval.

After the user explicitly accepts the displayed C2 set, the assistant can call
`accept_suggestions(data, reviewFingerprint, accepted_fields)` in the local
module. Supply all and only the accepted suggestion fields. For edits or rejected
suggestions, revise the input, increment the version and display a fresh review.
Target, principal, context, intent, defaults and suggestion changes invalidate the
old fingerprint. The returned request feeds local intake; it is not a load payload
and does not carry Core approval. Do not reconstruct acceptance from document text.

C3 defaults are disclosed once with their basis, without separate field approval.
Supplied default assertions remain unverified. A lookup's valid choices, a previous
profile's settings or a UI observation from another session do not establish the
current applicable tenant default. Unknown required defaults remain unresolved;
ask for an explicit value or obtain authoritative evidence through the selected
route. C4 blanks remain absent and cause no optional-text question. No review
helper enables live reads or removes the customer delivery boundary.

## Later mapping and returned identity

The lower-level [mapping schema](../schemas/recommendation-request.schema.json)
and `recommendation_contract.py` describe an existing bounded technical mapping.
They are not the business intake schema and do not expand this task's operation
scope. Do not pass assessed JSON to the loader without an explicit, qualified
mapping that accounts for every selected field, audience and resource.

Normal creation delegates numbering to Fusion. Capture a correlated returned
identity or use the bounded [guarded-discovery contract](guarded-discovery.md)
when selected by the supported route. Require complete successful load evidence,
exact receipt binding and independent number/ID/child readback. A title alone or
newest-row guess is insufficient. Keep discovery creation lineage unverified;
never replay an uncertain create.

## Explicit person-list representation

For a new file-backed person-number or email list, capture `representation` as
`expanded_people` or `native_file` on the audience, or use the optional Audiences
`Representation` column. Omission blocks intake for a choice. Native-file intent
is prepared locally using the shared byte validator and inline FILE encoder.
Workbook preparation requires current Recommendations key registration; live
execution remains gated on target qualification and independent membership checks;
never silently substitute individual Person criteria. Explicit expansion follows
[the list contract](variant-mapping.md#person-lists-and-analysis), and the local
proposal discloses that it creates fixed individual Person criteria. Existing
inline legacy lists keep their expansion behavior with a warning.


## Saved-worker-list assurance

For a new ordinary saved-list request, explicitly set `audienceAssurance: "native"`
on the audience object. Use `"strict"` for an advance secured roster/count/overlap
requirement. Omission preserves existing strict behavior; a failed strict request
never falls back. The optional Audiences worksheet header is `Audience assurance`.
This is local metadata, not a Fusion field. See [the contract](saved-list-assurance.md).
