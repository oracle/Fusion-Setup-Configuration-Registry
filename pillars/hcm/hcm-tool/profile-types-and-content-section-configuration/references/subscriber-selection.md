# Guided Person subscriber selection

Subscriber assignments are optional configuration, not an optional conversation
step for Person sections. For each Person section, preserve an already approved choice;
otherwise show the available choices and ask which to include before preparing
a submission candidate.

Model profiles, including Job, do not support subscribers. Skip catalog reads,
selection/decline questions and subscriber-field synchronization for every
non-Person target. Never carry Person assignments into a model section. Omitted
`subscribers` or `[]` is automatically not applicable; reject any nonempty list
or explicit `subscriber_sync` (including `false`). Native model assignment,
subscriber-property and translation members stay header-only. The closure
validator checks this even for a supplied ZIP; do not silently strip bad rows.
The remaining discovery and selection guidance applies only to Person.

## Discover and explain

Use the existing `resolve_profile_type_reference` lookup through the declared
Core REST client during configuration discovery/normalization. Fully paginate
`talentProfileSectionSubscribersLOV` using the resolver's existing eligible
Talent-subscriber predicate. Do not replace that predicate with the unfiltered
global catalog, a sample list, or another section's assignments. This is a
read-only lookup, not an FSM export or import. No live lookup starts from an
offline blank-template request; record the pending decision for later.

Locally format a complete response for review with:

```text
python3 scripts/list_subscriber_choices.py \
  --target-profile-type-code PERSON \
  --subscriber-response <complete-eligible-subscribers.json> \
  --content-type-id <selected-template-content-type-id>
```

The helper makes no Fusion calls and does not select or assign anything. Bind
its input to the selected environment and declared query; completeness checks
cannot establish provenance. Display every returned choice, not just a
recommendation. Use the returned business name/description and code, and note
any known content-type restriction. Explain a purpose only when supported by
metadata or maintained source guidance; otherwise say that the description is
unavailable. Catalog visibility is not proof of section assignment or access.

Explain: “Subscribers are the applications or features that use this section.
Here are the available choices for this setup.” Then ask:

“Which would you like to include? You can choose one or more, all the eligible
choices listed, or none.”

Do not preselect all, automatically enable a recommended choice, or require
technical IDs. Where the intended employee-profile outcome requires Talent
Profile, explain that dependency and recommend it; if declined, clarify the
changed outcome instead of silently assigning it or promising that outcome.
Selection approval is not the separate approval to import the immutable ZIP.

For an already approved subset, reuse the answer and resolve those exact
choices without asking again. If the user asks to see all options, show the full
eligible list while retaining the earlier selection until they change it.
An “all” answer expands only to the exact displayed eligible codes; do not add
newly discovered choices later without review. A failed/partial lookup is not
an empty catalog. Explain the failure and retain the pending decision. A
complete zero-result list should be disclosed and the user asked whether to
continue without subscribers, subject to the requested outcome's prerequisites.

## Record, prepare, and verify

- Omitted `subscribers`: not answered. Keep a draft only and ask after discovery.
- `subscribers: []`: the user explicitly chose none; record that decision.
- Nonempty `subscribers`: only the user's approved names/codes; resolve each to
  one exact predefined identity and reject ambiguity or incompatible scope.
- Excel: blank Subscribers rows mean pending; a sole `None` in `Subscribers!A5`
  explicitly declines. Do not mix `None` with selected names/codes.

Reuse an answered section-level synchronization choice. If needed and still
unanswered, explain it and ask Yes or No; blank is not No. Do not change global
Job-to-Position synchronization. Ask about subscriber-specific field settings
only when needed; offer eligible Summary/Detail properties, never hidden ones.
If their construction is unsupported, report that gap rather than silently
dropping an approved field selection.

The builder writes selected assignments in
`ORA_HRT_PROFILE_TYPE_CONTENT_SOURCE.csv`. Subscriber-property and translation
CSVs contain separate field settings and can remain header-only when no such
settings were requested. Do not describe those empty files as missing
assignments. Before preview, compare the exact assignment set to the decision,
run subscriber closure validation, and show included names, exclusions,
synchronization, and field-setting coverage in the package summary. An omitted
decision blocks strict preparation even if the parent-row gate passes. After
import, use the selected saved-settings readback; a catalog lookup alone cannot
prove the assignments were saved.
