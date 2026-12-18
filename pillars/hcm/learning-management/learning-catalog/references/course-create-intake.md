# Course and new-item intake

Collect missing business choices together and preserve answers across the Course,
SPL and Event steps. Select the existing project and active Run Book before
preparation. Intake suggestions are proposals, never submission approval.

## Default CAP first

For Self-Paced Learning, use its [single defaults review](../manage-self-paced-learning/SKILL.md#customer-interaction-one-defaults-review):
show CAP together with numbering, visibility and Draft status. **Continue** to
that displayed card accepts default CAP intent. Do not add this standalone CAP
question or a later visibility question. The standalone question below remains
for Course/Event intake when no shared choice has already been accepted.

When the user has not chosen a CAP, ask once: **Use the default Catalog
Administration Profile for this course and its new learning items?** Recommend
the default. Ask for a name or number only if they choose another profile.
Retain an already accepted default; do not ask again for its technical number.
Apply a shared choice to the new items unless the user specifies an override.

Retain accepted default intent as `cap_intent=system_default`. An absent choice
does not mean consent; continuing after the defaults card is an accepted choice.
Explicit choices use `cap_number` or `cap_name`.
`catalog_cap_intake.resolve(request, reads)` uses only the CAP owner's existing
bounded list and exact retrieval routes via `SharedReads`. For default selection,
require a complete target-matched listing with exactly one system default,
then exact retrieval confirming the same active, everyone-visible profile.
Missing, multiple, partial, conflicting or inactive results block resolution.
Never substitute the first accessible profile or create one automatically.

The returned request carries `cap_number` and the matching parent
`learningItemCatalogProfileNumber` (inside `inputs.event` for Events).
`catalog_foundations.collect` resolves accepted default/name intent before
identity collection and request binding, then retains the exact owner response.
Persist and use the returned request. Old evidence cannot authorize changed
inputs. This resolution does not establish contributor scope or write access;
keep each task's CAP and security checks, including Course-only exceptions.

## Normalize before readiness

Call `catalog_create_intake.normalize` and persist its result before collection.
It reuses Course description normalization and generates an omitted Event number
once through the Event owner. Reusing that result preserves the number. Preserve
supplied numbers and test create identity through the existing owner route.
It proposes the Course type when omitted. For Events, an explicit
`delivery_mode=webinar` or `in_person` maps to `ORA_WEBINAR` or `ORA_IN_PERSON`;
conflicting supplied types block. Without a delivery choice or supplied subtype,
leave the type unresolved. Never copy the generic `ORA_EVENT` Describe default.
Current target lookup evidence must validate the subtype before execution.

Use `self_paced_intake.normalize` for SPL business rows and their provenance.
Resolve parent format/type through the existing SPL parent-type reader; a URL
does not imply Article, Video or a particular wire code. Resolve Event type,
subtype and activity values through its declared reference readers. Preserve
the user's date, start/end time and zone in activities; Fusion derives the parent
schedule. Validate explicit Draft status and applicable visibility defaults.
Do not relabel incomplete request preparation as a target capability failure.

## Course catalog visibility

Collect **Catalog Visibility -> Scope** as **Open** or **Private**. With Private
selected, offer **Learning Items That Can Override the Selected Visibility**:
**Specialization**, **Community**, both or neither. Retain answers already supplied
and bundle missing choices with the existing Course intake. Do not infer learner
audience creation from Private scope or an override choice.

`catalog_create_intake.normalize` maps the business labels to
`learningItemVisibility=PUBLIC/PRIVATE` and independent
`learningItemLearningPathOverridesVisibility` / `learningItemCommunityOverridesVisibility`
`Y`/`N` fields. Explicit neither sends both `N`; omission adds no flags. Conflicts
block rather than selecting one answer. This applies to parent-only and supported
combined existing SPL/Event creates. Follow [Course catalog visibility](../manage-courses/references/catalog-visibility.md)
for accepted input shapes and the unchanged metadata, capture, approval and readback gates.

## URL delivery choices

Web links use the existing Web URL child path. Keep the original URL when that
delivery was selected. Do not infer upload or embedding from a YouTube URL.

For a requested or proposed YouTube embedding option, use
`self_paced_youtube.proposal(request)` to prepare a separate candidate. It accepts
single-video `watch?v=`, `youtu.be/` and `/embed/` URLs and normalizes them to the
[documented iframe URL](https://developers.google.com/youtube/player_parameters).
It retains numeric start/end offsets, removes only sharing parameters `si` and
`feature`, and rejects playlists, unknown parameters and ambiguous formats.
It adds `displayMode=ORA_WLF_EMBED`; autoplay is not added.

Collect fresh `self_paced_content_contract.collect_observation` evidence for that
candidate through Catalog foundations. Offer embedding only when
`self_paced_youtube.available` passes: the exact current template, writable fields,
enabled advertised display value and request binding must all qualify. Show the
original and normalized URLs. Acceptance selects that candidate and requires
ordinary final validation; it does not reuse evidence for another request.
Explain that video-owner restrictions and Fusion learner playback still need
verification. If unsupported, offer the web link; never silently change a selected
delivery mode. A previously accepted web link does not need this optional probe.
